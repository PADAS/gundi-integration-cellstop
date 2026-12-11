from pydantic import SecretStr, Field, validator
from app.services.utils import GlobalUISchemaOptions
from .core import PullActionConfiguration, AuthActionConfiguration, ExecutableActionMixin


DEFAULT_SUBJECT_TYPE = "truck"


class AuthenticateConfig(AuthActionConfiguration, ExecutableActionMixin):
    username: str
    password: SecretStr = Field(..., format="password")

    ui_global_options: GlobalUISchemaOptions = GlobalUISchemaOptions(
        order=[
            "username",
            "password",
        ],
    )


class PullObservationsConfig(PullActionConfiguration):
    endpoint: str = "mobile/vehicles"
    subject_type: str = Field(
        DEFAULT_SUBJECT_TYPE,
        title="Subject type",
        description=(
            "The EarthRanger subject type given to vehicles seen for the first time, for example car "
            "or truck. Defaults to truck. Vehicles already in EarthRanger keep their type."
        ),
    )

    @validator("subject_type", pre=True)
    def _blank_subject_type_is_the_default(cls, value):
        if isinstance(value, str):
            value = value.strip()
        return value or DEFAULT_SUBJECT_TYPE

