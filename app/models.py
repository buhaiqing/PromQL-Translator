"""
Prometheus Alert Rule Translator Core Module.

This module contains the core translation logic that converts natural language
descriptions of Prometheus alert rules into PromQL expressions.
"""

from typing import Optional
from pydantic import BaseModel, Field


class TranslationRequest(BaseModel):
    """Request model for alert rule translation."""

    natural_language: str = Field(
        ..., description="Natural language description of the Prometheus alert rule"
    )
    metric_name: Optional[str] = Field(
        None, description="Optional metric name to use in the PromQL expression"
    )
    additional_context: Optional[str] = Field(
        None, description="Optional additional context for the translation"
    )


class TranslationResponse(BaseModel):
    """Response model with translated PromQL expression."""

    success: bool = Field(..., description="Whether translation was successful")
    promql: Optional[str] = Field(None, description="Generated PromQL expression")
    natural_language: str = Field(..., description="Original natural language input")
    error: Optional[str] = Field(
        None, description="Error message if translation failed"
    )


class AlertRuleTemplate(BaseModel):
    """Template for alert rule generation."""

    name: str = Field(..., description="Name of the alert")
    description: str = Field(..., description="Description of what the alert detects")
    promql: str = Field(..., description="PromQL expression")
    labels: dict = Field(default_factory=dict, description="Labels for the alert")
    annotations: dict = Field(
        default_factory=dict, description="Annotations for the alert"
    )
