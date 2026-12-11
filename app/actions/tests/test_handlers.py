from datetime import datetime

import pytest

from app.actions import handlers
from app.actions.client import VehiclesResponse
from app.actions.configurations import PullObservationsConfig


def _vehicle():
    return VehiclesResponse(
        deviceId=101,
        x=36.82,
        y=-1.28,
        name="Patrol 1",
        timeStr=datetime(2026, 12, 1, 10, 0, 0),
    )


@pytest.mark.parametrize("configured, expected", [(None, "truck"), ("", "truck"), ("  car ", "car")])
def test_pull_config_subject_type_defaults_to_truck(configured, expected):
    data = {} if configured is None else {"subject_type": configured}

    assert PullObservationsConfig.parse_obj(data).subject_type == expected


@pytest.mark.asyncio
async def test_pull_observations_sends_the_configured_subject_type(mocker, integration_v2, mock_publish_event):
    mocker.patch("app.services.activity_logger.publish_event", mock_publish_event)
    mocker.patch.object(handlers.client, "get_vehicles_positions", mocker.AsyncMock(return_value=[_vehicle()]))
    state_manager = mocker.patch.object(handlers, "state_manager")
    state_manager.get_state = mocker.AsyncMock(return_value=None)
    state_manager.set_state = mocker.AsyncMock()
    send_observations = mocker.patch.object(
        handlers, "send_observations_to_gundi", mocker.AsyncMock(return_value=[{}])
    )

    await handlers.action_pull_observations(
        integration=integration_v2, action_config=PullObservationsConfig(subject_type="car")
    )

    observations = send_observations.await_args.kwargs["observations"]
    assert [o["subject_type"] for o in observations] == ["car"]


def test_type_description_defaults_to_the_portal_text():
    from app import settings

    assert settings.INTEGRATION_TYPE_DESCRIPTION == "Vehicle locations from CellStop."
