class AppError(Exception):
    source = "app"

    def to_dict(self):
        return {"source": self.source, "message": str(self)}


class ConfigError(AppError):
    source = "config"


class ZohoAuthError(AppError):
    source = "zoho_auth"


class ZohoApiError(AppError):
    source = "zoho_api"


class OpenAIAuthError(AppError):
    source = "openai_auth"


class OpenAIAPIError(AppError):
    source = "openai_api"
