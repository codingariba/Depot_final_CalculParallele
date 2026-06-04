from datetime import datetime
from typing import List, Tuple
import logging

from src.models import Actuator, SensorReading, ValidationError

logger = logging.getLogger("ingestion.validator")

def validate_actuator(a: Actuator) -> List[ValidationError]:
    errors = []

    if not a.actuator_id.strip():
        errors.append(ValidationError(a.actuator_id, "actuator_id", "Obligatoire"))
    if a.state.upper() not in ["ON", "OFF"]:
        errors.append(ValidationError(a.actuator_id, "state", "Valeur ON/OFF attendue"))
    try:
        datetime.fromisoformat(a.timestamp)
    except:
        errors.append(ValidationError(a.actuator_id, "timestamp", "Format ISO attendu"))

    return errors


def validate_single_reading(r: SensorReading) -> List[ValidationError]:
    errors = []

    # Validation capteurs existants
    if not r.sensor_id.strip():
        errors.append(ValidationError(r.sensor_id, "sensor_id", "Obligatoire"))
    if not r.site_id.strip():
        errors.append(ValidationError(r.sensor_id, "site_id", "Obligatoire"))
    if not (-50 <= r.temperature <= 60):
        errors.append(ValidationError(r.sensor_id, "temperature", "Hors plage [-50,60]"))
    if not (0 <= r.humidity <= 100):
        errors.append(ValidationError(r.sensor_id, "humidity", "Hors plage [0,100]"))
    if r.irrigation.upper() not in ["ON","OFF"]:
        errors.append(ValidationError(r.sensor_id, "irrigation", "Valeur ON/OFF attendue"))
    try:
        datetime.fromisoformat(r.timestamp)
    except:
        errors.append(ValidationError(r.sensor_id, "timestamp", "Format ISO attendu"))

    for a in r.actuators:
        errors.extend(validate_actuator(a))

    return errors

def validate_readings(readings: List[SensorReading]) -> Tuple[List[SensorReading], List[ValidationError]]:
    accepted, all_errors = [], []
    for r in readings:
        errs = validate_single_reading(r)
        if errs:
            all_errors.extend(errs)
            logger.warning(f"Lecture rejetée [{r.sensor_id}] {len(errs)} erreur(s)")
        else:
            accepted.append(r)
    logger.info(f"Validation terminée : {len(accepted)} acceptées, {len(all_errors)} erreurs")
    return accepted, all_errors

