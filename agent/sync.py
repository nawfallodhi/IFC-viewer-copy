import requests
from . import config
from .auth import get_headers

def push_bim_snapshot(snapshot: dict) -> bool:
    """
    pushes a BIM snapshot to the cloud
    called after Richard's IFC/Revit processing completes
    placeholder until Richard's sync pipeline is ready
    """
    try:
        response = requests.post(
            f"{config.API_URL}/bim/snapshot",
            json=snapshot,
            headers=get_headers()
        )

        if response.status_code == 200:
            print("BIM snapshot pushed to cloud successfully")
            return True
        else:
            print(f"Snapshot push failed: {response.status_code}")
            return False

    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers to push snapshot")
        return False


def pull_bim_snapshot(project_id: str) -> dict | None:
    """
    pulls latest BIM snapshot from cloud
    placeholder until Richard's sync pipeline is ready
    """
    try:
        response = requests.get(
            f"{config.API_URL}/bim/snapshot",
            headers=get_headers(),
            params={"project_id": project_id}
        )

        if response.status_code == 200:
            return response.json()
        else:
            print(f"Snapshot pull failed: {response.status_code}")
            return None

    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers to pull snapshot")
        return None