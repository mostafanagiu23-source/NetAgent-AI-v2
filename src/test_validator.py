
from src.core.data_validator import validate_observation, validate_batch


valid_data = {
    "device_id": "SW-Core",
    "device_name": "Core Switch",
    "device_type": "Multilayer Switch",
    "timestamp": "2026-12-18T12:00:00+02:00",
    "source": "SNMP",
    "metric": "cpu_usage",
    "value": 45.5,
    "unit": "percent",
    "status": "normal"
}

invalid_data = valid_data.copy()
invalid_data["value"] = 150

availability_data = valid_data.copy()
availability_data["metric"] = "device_availability"
availability_data["value"] = 1
availability_data["unit"] = "boolean"

invalid_availability = availability_data.copy()
invalid_availability["value"] = 2


print("TEST 1: Valid CPU Observation")
print(validate_observation(valid_data))

print("\nTEST 2: Invalid CPU Observation")
print(validate_observation(invalid_data))

print("\nTEST 3: Device Availability")
print(validate_observation(availability_data))

print("\nTEST 4: Invalid Device Availability")
print(validate_observation(invalid_availability))

print("\nTEST 5: Batch Validation")

accepted, rejected = validate_batch([
    valid_data,
    invalid_data,
    availability_data,
    invalid_availability
])

print("Accepted:", len(accepted))
print("Rejected:", len(rejected))

if len(accepted) == 2 and len(rejected) == 2:
    print("\nALL TESTS PASSED")
else:
    print("\nTEST FAILED")
