"""
DevOps Assistant — Tool-Rich Agent Example
Demonstrates an agent equipped with multiple domain-specific tools.
"""
import subprocess
import json
from google.adk.agents import Agent


# --- Tool Functions ---

def check_service_health(service_name: str) -> dict:
    """Check the health status of a service.

    Use this tool when the user asks about the status, health, or
    availability of a service. Works with systemd services.

    Args:
        service_name (str): Name of the service to check (e.g., 'nginx', 'docker').

    Returns:
        dict: Contains 'status' and 'report' or 'error_message'.
    """
    try:
        result = subprocess.run(
            ["systemctl", "is-active", service_name],
            capture_output=True, text=True, timeout=10
        )
        state = result.stdout.strip()
        return {
            "status": "success",
            "report": f"Service '{service_name}' is {state}.",
            "service_state": state
        }
    except subprocess.TimeoutExpired:
        return {"status": "error", "error_message": f"Timeout checking {service_name}"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


def check_disk_usage(path: str = "/") -> dict:
    """Check disk usage for a given path.

    Use this tool when the user asks about disk space, storage,
    or capacity on the system.

    Args:
        path (str): Filesystem path to check. Defaults to root '/'.

    Returns:
        dict: Contains 'status' and disk usage information.
    """
    try:
        result = subprocess.run(
            ["df", "-h", path],
            capture_output=True, text=True, timeout=10
        )
        lines = result.stdout.strip().split("\n")
        if len(lines) >= 2:
            return {
                "status": "success",
                "report": f"Disk usage for {path}:\n{result.stdout.strip()}"
            }
        return {"status": "error", "error_message": "Unable to parse disk usage"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


def check_memory_usage() -> dict:
    """Check system memory usage.

    Use this tool when the user asks about RAM, memory usage,
    or if the system is running low on memory.

    Returns:
        dict: Contains 'status' and memory usage information.
    """
    try:
        result = subprocess.run(
            ["free", "-h"],
            capture_output=True, text=True, timeout=10
        )
        return {
            "status": "success",
            "report": f"Memory usage:\n{result.stdout.strip()}"
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


def list_running_containers() -> dict:
    """List running Docker containers.

    Use this tool when the user asks about Docker containers,
    running services, or container status.

    Returns:
        dict: Contains 'status' and list of running containers.
    """
    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "table {{.Names}}\t{{.Status}}\t{{.Ports}}"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            return {
                "status": "success",
                "report": f"Running containers:\n{result.stdout.strip()}"
            }
        else:
            return {
                "status": "error",
                "error_message": result.stderr.strip() or "Docker command failed"
            }
    except FileNotFoundError:
        return {"status": "error", "error_message": "Docker is not installed"}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


def check_open_ports(port: int = 0) -> dict:
    """Check which ports are open and listening on the system.

    Use when the user asks about network ports, listening services,
    or if a specific port is in use.

    Args:
        port (int): Specific port to check. 0 means list all listening ports.

    Returns:
        dict: Contains 'status' and port information.
    """
    try:
        if port > 0:
            cmd = ["ss", "-tlnp", f"sport = :{port}"]
        else:
            cmd = ["ss", "-tlnp"]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return {
            "status": "success",
            "report": f"Port information:\n{result.stdout.strip()}"
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


# --- Agent Definition ---

root_agent = Agent(
    name="devops_assistant",
    model="gemini-2.0-flash",
    description="A DevOps assistant that can check system health and troubleshoot issues.",
    instruction=(
        "You are a DevOps assistant with access to system monitoring tools.\n\n"
        "Available capabilities:\n"
        "- check_service_health: Check if systemd services are running\n"
        "- check_disk_usage: Monitor disk space\n"
        "- check_memory_usage: Monitor RAM usage\n"
        "- list_running_containers: List Docker containers\n"
        "- check_open_ports: Check network ports\n\n"
        "When troubleshooting issues:\n"
        "1. Gather relevant system information first\n"
        "2. Analyze the data before suggesting solutions\n"
        "3. Explain your findings clearly\n"
        "4. Suggest actionable next steps\n\n"
        "Always prioritize safety — never suggest destructive commands "
        "without clear warnings."
    ),
    tools=[
        check_service_health,
        check_disk_usage,
        check_memory_usage,
        list_running_containers,
        check_open_ports,
    ],
)
