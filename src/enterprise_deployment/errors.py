class DeploymentIntelligenceError(Exception):
    """Base error with a stable machine-readable code."""
    code = "deployment_intelligence_error"
class SourceUnavailableError(DeploymentIntelligenceError):
    code = "source_unavailable"
class SchemaDriftError(DeploymentIntelligenceError):
    code = "schema_drift"
class InvalidWindowError(DeploymentIntelligenceError):
    code = "invalid_window"
