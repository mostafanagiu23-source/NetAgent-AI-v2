
import asyncio
from src.collector.device_inventory import DEVICES
from pysnmp.hlapi.v3arch.asyncio import (
    SnmpEngine,
    CommunityData,
    UdpTransportTarget,
    ContextData,
    ObjectType,
    ObjectIdentity,
    get_cmd
)


SNMP_COMMUNITY = "NetAgentRO"
SNMP_PORT = 161


async def get_snmp_value(device_ip, oid):
    """
    Retrieve one SNMP value from a network device.
    """

    snmp_engine = SnmpEngine()

    try:
        transport = await UdpTransportTarget.create(
            (device_ip, SNMP_PORT),
            timeout=3,
            retries=1
        )

        error_indication, error_status, error_index, var_binds = await get_cmd(
            snmp_engine,
            CommunityData(SNMP_COMMUNITY, mpModel=1),
            transport,
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )

        if error_indication:
            raise RuntimeError(str(error_indication))

        if error_status:
            raise RuntimeError(
                f"{error_status.prettyPrint()} at "
                f"{error_index}"
            )

        results = []

        for name, value in var_binds:
            results.append({
                "oid": name.prettyPrint(),
                "value": value.prettyPrint()
            })

        return results

    finally:
        snmp_engine.close_dispatcher()


def collect_device_info(device_ip):
    """
    Collect basic device information using SNMP.
    """

    sys_name_oid = "1.3.6.1.2.1.1.5.0"

    return asyncio.run(
        get_snmp_value(device_ip, sys_name_oid)
    )
def collect_all_devices():
    """
    Collect basic SNMP information from all registered devices.
    """

    results = []

    for device in DEVICES:
        try:
            snmp_data = collect_device_info(device["ip"])

            results.append({
                **device,
                "status": "success",
                "snmp_data": snmp_data,
                "error": None
            })

        except Exception as error:
            results.append({
                **device,
                "status": "failed",
                "snmp_data": [],
                "error": str(error)
            })

    return results
