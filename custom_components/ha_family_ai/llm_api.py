"""V2.0.3 Home Assistant LLM API & Assist Tools for HA Family AI."""

from __future__ import annotations

from typing import Any

from .const import DOMAIN

_UNSUB_KEY = f"{DOMAIN}_llm_api_unsub"


def _get_query_engine(hass: Any) -> Any:
    for entry in hass.config_entries.async_entries(DOMAIN):
        rt = getattr(entry, "runtime_data", None)
        if rt is not None and getattr(rt, "query_engine", None) is not None:
            return rt.query_engine
    return None


async def async_register_llm_api(hass: Any) -> None:
    """Register read-only Family AI tools with HA's native LLM API if supported."""
    if hass.data.get(_UNSUB_KEY) is not None:
        return
    try:
        import voluptuous as vol  # type: ignore[import-not-found]
        from homeassistant.helpers import llm  # type: ignore[import-not-found]
    except ImportError:
        return

    class _FamilyTool(llm.Tool):  # type: ignore[misc]
        def __init__(self, tool_name: str, desc: str, schema: vol.Schema, fn: Any) -> None:
            self.name = tool_name
            self.description = desc
            self.parameters = schema
            self._fn = fn

        async def async_call(self, hass_obj: Any, tool_input: Any, llm_context: Any) -> dict[str, Any]:
            qe = _get_query_engine(hass_obj)
            if qe is None:
                return {"error": "HA Family AI chưa sẵn sàng."}
            return self._fn(qe, dict(getattr(tool_input, "tool_args", None) or {}))

    class FamilyAILLMAPI(llm.API):  # type: ignore[misc]
        def __init__(self, hass_obj: Any) -> None:
            super().__init__(hass=hass_obj, id=f"{DOMAIN}_llm_api", name="Trợ lý gia đình AI")

        async def async_get_api_instance(self, llm_context: Any) -> Any:
            when_schema = vol.Schema({vol.Optional("when", default="hôm nay"): str})
            stu_when_schema = vol.Schema({
                vol.Optional("student", default="all"): str,
                vol.Optional("when", default="hôm nay"): str,
            })
            stu_schema = vol.Schema({vol.Optional("student", default="all"): str})
            tools = [
                _FamilyTool("get_family_agenda", "Lấy tổng hợp sự kiện, nhắc việc và lịch học gia đình theo ngày/tuần.", when_schema, lambda q, a: q.get_family_agenda(a.get("when", "hôm nay"))),
                _FamilyTool("get_school_schedule", "Lấy thời khóa biểu ở trường của học sinh (hoặc tất cả học sinh).", stu_when_schema, lambda q, a: q.get_school_schedule(a.get("student", "all"), a.get("when", "hôm nay"))),
                _FamilyTool("get_extra_classes", "Lấy lịch học thêm, giáo viên và địa chỉ của học sinh.", stu_when_schema, lambda q, a: q.get_extra_classes(a.get("student", "all"), a.get("when", "hôm nay"))),
                _FamilyTool("get_next_class", "Lấy buổi học tiếp theo (chưa diễn ra) của học sinh.", stu_schema, lambda q, a: q.get_next_class(a.get("student", "all"))),
                _FamilyTool("get_pickup_schedule", "Lấy giờ đưa đi học thêm của học sinh.", stu_when_schema, lambda q, a: q.get_pickup_schedule("pickup", a.get("student", "all"), a.get("when", "hôm nay")) if hasattr(q, "get_pickup_schedule") else q.get_pickup_dropoff("pickup", a.get("student", "all"), a.get("when", "hôm nay"))),
                _FamilyTool("get_dropoff_schedule", "Lấy giờ đón về từ lớp học thêm của học sinh.", stu_when_schema, lambda q, a: q.get_pickup_dropoff("dropoff", a.get("student", "all"), a.get("when", "hôm nay"))),
                _FamilyTool("get_family_events", "Lấy sự kiện gia đình, sinh nhật, ngày giỗ theo ngày/tuần.", when_schema, lambda q, a: q.get_family_events(a.get("when", "hôm nay"))),
                _FamilyTool("get_reminders", "Lấy danh sách nhắc việc / công việc chưa hoàn thành.", when_schema, lambda q, a: q.get_reminders(a.get("when", "hôm nay"), only_pending=True)),
                _FamilyTool("get_student_schedule", "Lấy cả lịch ở trường và học thêm của học sinh.", stu_when_schema, lambda q, a: q.get_student_schedule(a.get("student", "all"), a.get("when", "hôm nay"))),
                _FamilyTool("get_lunar_info", "Quy đổi và xem ngày âm lịch, Can Chi theo ngày dương.", when_schema, lambda q, a: q.get_lunar_info(a.get("when", "hôm nay"))),
            ]
            return llm.APIInstance(
                api=self,
                api_prompt=(
                    "Bạn có quyền truy vấn dữ liệu Trợ lý gia đình AI (lịch học ở trường, học thêm, đưa đón, "
                    "sự kiện gia đình, nhắc việc, âm lịch). Luôn gọi tool để lấy dữ liệu thật, không tự bịa lịch."
                ),
                llm_context=llm_context,
                tools=tools,
                custom_serializer=llm.selector_serializer,
            )

    try:
        unsub = llm.async_register_api(hass, FamilyAILLMAPI(hass))
        hass.data[_UNSUB_KEY] = unsub
    except Exception:  # noqa: BLE001
        pass


def async_unregister_llm_api(hass: Any) -> None:
    """Unregister Family AI LLM API when last config entry unloads."""
    unsub = hass.data.pop(_UNSUB_KEY, None)
    if callable(unsub):
        try:
            unsub()
        except Exception:  # noqa: BLE001
            pass
