from typing import Optional
from openai import OpenAI
from app.models import TranslationRequest, TranslationResponse
import os
import yaml
import pkg_resources
import logging

# 配置日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class AlertRuleTranslator:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "sk-")
        self.model = model or "qwen-plus"
        base_url = os.environ.get(
            "OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
        self.client = OpenAI(api_key=self.api_key, base_url=base_url)
        self._init_prompt_templates()

    def _init_prompt_templates(self):
        # Load few-shot examples from configuration file
        examples_prompt = self._load_few_shot_examples()

        self.system_prompt = f"""You are an expert Prometheus and PromQL specialist.
Your task is to translate natural language descriptions of alert conditions into valid PromQL expressions.

Translate natural language to PromQL:
- Use proper Prometheus metric names and functions
- Include appropriate rate(), irate(), or increase() for counters
- Use correct aggregation functions (sum, avg, min, max, topk, etc.)
- Include label selectors when mentioned in the natural language
- Use proper time ranges with [5m], [10m], etc.
- Return ONLY the PromQL expression, no explanations or markdown formatting
- For alerts: expr: <expression> > <threshold>
- Do not include 'for', 'labels', or 'annotations' fields - just the expression

Examples:
{examples_prompt}"""

    async def translate(self, request: TranslationRequest) -> TranslationResponse:
        try:
            # 记录翻译请求（不记录敏感内容）
            logger.info(f"Processing translation request for metric: {request.metric_name}")
            
            user_prompt = self._build_user_prompt(request)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
                max_tokens=200,
                top_p=1.0,
            )

            content = response.choices[0].message.content
            if content is None:
                logger.warning("Received empty response from AI service")
                raise ValueError("Empty response from AI service")
            promql = content.strip()
            promql = self._clean_promql(promql)
            
            logger.info("Translation completed successfully")
            return TranslationResponse(
                success=True, promql=promql, natural_language=request.natural_language
            )

        except Exception as e:
            # 记录详细的错误信息但不暴露给客户端
            logger.error(f"Translation failed: {type(e).__name__}: {str(e)}", exc_info=True)
            
            # 返回通用错误信息给客户端
            error_message = "Translation service temporarily unavailable. Please try again later."
            if isinstance(e, ValueError) and "Empty response" in str(e):
                error_message = "AI service returned empty response. Please check your input."
            
            return TranslationResponse(
                success=False,
                promql=None,
                natural_language=request.natural_language,
                error=error_message,
            )

    def _build_user_prompt(self, request: TranslationRequest) -> str:
        prompt = request.natural_language

        if request.metric_name:
            prompt += f"\n\nUse metric name: {request.metric_name}"

        if request.additional_context:
            prompt += f"\n\nAdditional context: {request.additional_context}"

        return prompt

    def _load_few_shot_examples(self) -> str:
        """Load few-shot examples from YAML configuration file."""
        try:
            # Try to load from installed package resources first
            config_path = pkg_resources.resource_filename(
                "app", "../config/few_shot_examples.yaml"
            )

            # If that fails, try relative path
            if not os.path.exists(config_path):
                config_path = os.path.join(
                    os.path.dirname(__file__), "..", "config", "few_shot_examples.yaml"
                )
                config_path = os.path.abspath(config_path)

            with open(config_path, "r", encoding="utf-8") as file:
                config = yaml.safe_load(file)
                examples = config.get("examples", [])

                # Format examples for the prompt
                formatted_examples = []
                for example in examples:
                    input_text = example.get("input", "")
                    output_text = example.get("output", "")
                    formatted_examples.append(
                        f'Input: "{input_text}"\nOutput: {output_text}\n'
                    )

                return "\n".join(formatted_examples)

        except Exception as e:
            # Fallback to hardcoded examples if config loading fails
            print(f"Warning: Could not load few-shot examples from config: {e}")
            return """Input: "Alert when CPU usage is above 80%"
Output: 100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80

Input: "Alert when memory usage exceeds 90%"
Output: (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100 > 90

Input: "High error rate above 5% in the last 5 minutes"
Output: (sum by(job) (rate(http_requests_total{status=~"5.."}[5m])) / sum by(job) (rate(http_requests_total[5m]))) * 100 > 5

Input: "Service is down"
Output: up{job=~".*"} == 0

Input: "Disk usage above 85%"
Output: (1 - (node_filesystem_avail_bytes / node_filesystem_size_bytes)) * 100 > 85"""

    def _clean_promql(self, promql: str) -> str:
        promql = promql.replace("```promql", "").replace("```", "").strip()
        if promql.startswith("`expr:"):
            promql = promql[6:].strip()
        if promql.startswith("expr:"):
            promql = promql[5:].strip()
        promql = promql.rstrip(".;").strip()
        promql = promql.strip("`")
        return promql
