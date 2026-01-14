from flask import Flask, request, jsonify
import model
from logic import EventLogic, LogicException, DateFormatException

app = Flask(__name__)

logic = EventLogic()

class ApiException(Exception):
    pass

def _from_raw(raw_event: str) -> model.Event:
    parts = [p.strip() for p in raw_event.split("|")]
    if len(parts) != 3:
        raise ApiException("format must be: YYYY-MM-DD|title|text")

    event = model.Event()
    event.event_id = None
    event.date = parts[0]
    event.title = parts[1]
    event.text = parts[2]
    return event

def _to_raw(event: model.Event) -> str:
    return f"{event.date}|{event.title}|{event.text}"

LINK_ROOT = "/api/v1"
CAL_API_ROOT = LINK_ROOT + "/calendar"

@app.route(CAL_API_ROOT + "/", methods = ["POST"])

def create_events():
    raw = request.get_data(as_text=True)

    try:
        event = _from_raw(raw)
        event_id = logic.create(event)
        return jsonify({"id": event_id}), 201
        
    except ApiException as ex:
        return jsonify({"error": str(ex)}), 400
    except DateFormatException as ex:
        return jsonify({"error": str(ex)}), 400
    except LogicException as ex:
        msg = str(ex)
        if "only one event per day" in msg:
            return jsonify({"error": msg}), 409
        return jsonify({"error": msg}), 400
    
@app.route(CAL_API_ROOT + "/", methods = ["GET"])

def read_all_events():
    events = logic.list()
    return jsonify([{"id": e.event_id, "data": _to_raw(e)} for e in events]), 200

@app.route(CAL_API_ROOT + "/<event_id>/", methods = ["GET"])

def read_event(event_id: str):
    try:
        e = logic.read(event_id)
        return jsonify({"id": e.event_id, "data": _to_raw(e)}), 200
    except LogicException as ex:
        return jsonify({"error": str(ex)}), 404

@app.route(CAL_API_ROOT + "/<event_id>/", methods = ["PUT"])

def update_events(event_id: str):
    raw = request.get_data(as_text=True)
    try:
        event = _from_raw(raw)
        logic.update(event_id, event)
        return jsonify({"status": "updated", "id": event_id}), 200

    except ApiException as ex:
        return jsonify({"error": str(ex)}), 400
    except DateFormatException as ex:
        return jsonify({"error": str(ex)}), 400
    except LogicException as ex:
        msg = str(ex)
        if "only one event per day" in msg:
            return jsonify({"error": msg}), 409
        if "not found" in msg:
            return jsonify({"error": msg}), 404
        return jsonify({"error": msg}), 400

@app.route(CAL_API_ROOT + "/<event_id>/", methods = ["DELETE"])

def delete_events(event_id: str):
    try:
        logic.delete(event_id)
        return jsonify({"status": "deleted", "id": event_id}), 200
    except LogicException as e:
        return jsonify({"error": str(e)}), 404