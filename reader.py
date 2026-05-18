import sys
import re

#Regex validation helpers

def valid_id(id_str: str) -> bool:
    """
    Validate if an ID consists of uppercase letters followed by a non-negative integer.

    Args:
        id_str: The ID string to validate.

    Returns:
        bool: True if valid, False otherwise.
    """
    return bool(re.fullmatch(r'[A-Z]+(0|[1-9]\d*)', id_str))


def valid_zone(zone: str) -> bool:
    """
    Validate if a zone consists only of uppercase alphabetical characters.

    Args:
        zone: The zone string to validate.

    Returns:
        bool: True if valid, False otherwise.
    """
    return bool(re.fullmatch(r'[A-Z]+', zone))


def valid_int(s: str) -> bool:
    """
    Validate if a string is a valid integer with no leading zeros.

    Args:
        s: The string to validate.

    Returns:
        bool: True if valid, False otherwise.
    """
    return bool(re.fullmatch(r'-?(0|[1-9]\d*)', s))


def valid_float(s: str) -> bool:
    """
    Validate if a string is a valid float with no redundant trailing zeros.

    Args:
        s: The string to validate.

    Returns:
        bool: True if valid, False otherwise.
    """
    return bool(re.fullmatch(r'-?(0|[1-9]\d*)(\.(0|[0-9]*[1-9]))?', s))


#generic CSV reader
def read_to_table(path: str) -> list:
    """
    Read a CSV file and return a list of dictionaries.

    Args:
        path: Path to the CSV file.

    Returns:
        list: A list of dictionaries representing the CSV rows.
    """
    rows = []
    with open(path, 'r') as file:
        lines = file.readlines()

    if not lines:
        return rows

    headers = [h.strip() for h in lines[0].split(',')]

    for line in lines[1:]:
        line = line.strip()
        if line:
            values = [v.strip() for v in line.split(',')]
            row = dict(zip(headers, values))
            rows.append(row)

    return rows


#Typed, validated readers 
def read_robots(robots_path: str) -> list:
    """
    Return a validated table of robots.

    Args:
        robots_path: Path to the robots CSV.

    Returns:
        list: A list of validated robot dictionaries.
    """
    robots = []

    for row in read_to_table(robots_path):
        robot_id        = row.get('robot_id', '')
        battery_str     = row.get('battery_level', '')
        max_load_str    = row.get('max_load', '')
        zone            = row.get('zone', '')

        #ID format
        if not valid_id(robot_id):
            print(f"Warning: Robot {robot_id} has invalid ID ({robot_id}).",
                  file=sys.stderr)
            continue

        #battery_level: must be a valid int, then in [0,100]
        if not valid_int(battery_str):
            print(f"Warning: Robot {robot_id} has invalid battery level ({battery_str}).",
                  file=sys.stderr)
            continue
        battery_level = int(battery_str)
        if not (0 <= battery_level <= 100):
            print(f"Warning: Robot {robot_id} has invalid battery level ({battery_level}).",
                  file=sys.stderr)
            continue

        #max_load: must be a valid float, then greater or equal 0
        if not valid_float(max_load_str):
            print(f"Warning: Robot {robot_id} has invalid max load ({max_load_str}).",
                  file=sys.stderr)
            continue
        max_load = float(max_load_str)
        if max_load < 0:
            print(f"Warning: Robot {robot_id} has invalid max load ({max_load}).",
                  file=sys.stderr)
            continue

        # zone
        if not valid_zone(zone):
            print(f"Warning: Robot {robot_id} has invalid zone ({zone}).",
                  file=sys.stderr)
            continue

        robots.append({
            'robot_id':      robot_id,
            'battery_level': battery_level,
            'max_load':      max_load,
            'zone':          zone,
        })

    return robots


def read_destinations(destinations_path: str) -> list:
    """
    Return a validated table of destinations.

    Args:
        destinations_path: Path to the destinations CSV.

    Returns:
        list: A list of validated destination dictionaries.
    """
    destinations = []

    for row in read_to_table(destinations_path):
        destination_id  = row.get('destination_id', '')
        zone            = row.get('zone', '')

        if not valid_id(destination_id):
            print(f"Warning: Destination {destination_id} has invalid ID ({destination_id}).",
                  file=sys.stderr)
            continue

        if not valid_zone(zone):
            print(f"Warning: Destination {destination_id} has invalid zone ({zone}).",
                  file=sys.stderr)
            continue

        destinations.append({
            'destination_id': destination_id,
            'zone':           zone,
        })

    return destinations


def read_packages(packages_path: str) -> list:
    """
    Return a validated table of packages.

    Args:
        packages_path: Path to the packages CSV.

    Returns:
        list: A list of validated package dictionaries.
    """
    packages = []

    for row in read_to_table(packages_path):
        package_id  = row.get('package_id', '')
        weight_str  = row.get('weight', '')

        if not valid_id(package_id):
            print(f"Warning: Package {package_id} has invalid ID ({package_id}).",
                  file=sys.stderr)
            continue

        if not valid_float(weight_str):
            print(f"Warning: Package {package_id} has invalid weight ({weight_str}).",
                  file=sys.stderr)
            continue
        weight = float(weight_str)
        if weight < 0:
            print(f"Warning: Package {package_id} has invalid weight ({weight}).",
                  file=sys.stderr)
            continue

        packages.append({
            'package_id': package_id,
            'weight':     weight,
        })

    return packages


def read_tasks(tasks_path: str, destination_ids: list, package_ids: list) -> list:
    """
    Return a validated table of tasks.

    Args:
        tasks_path: Path to the tasks CSV.
        destination_ids: List of valid destination IDs.
        package_ids: List of valid package IDs.

    Returns:
        list: A list of validated task dictionaries.
    """
    tasks = []

    for row in read_to_table(tasks_path):
        task_id    = row.get('task_id', '')
        source_id  = row.get('source_id', '')
        target_id  = row.get('target_id', '')
        package_id = row.get('package_id', '')
        status     = row.get('status', '')

        #ID format 
        if not valid_id(task_id):
            print(f"Warning: Task {task_id} has invalid ID ({task_id}).",
                  file=sys.stderr)
            continue

        #Foreign-key checks
        if source_id not in destination_ids:
            print(f"Warning: Task {task_id} has invalid source ID ({source_id}).",
                  file=sys.stderr)
            continue

        if target_id not in destination_ids:
            print(f"Warning: Task {task_id} has invalid target ID ({target_id}).",
                  file=sys.stderr)
            continue

        if package_id not in package_ids:
            print(f"Warning: Task {task_id} has invalid package ID ({package_id}).",
                  file=sys.stderr)
            continue

        # Status
        if status not in ('pending', 'complete'):
            print(f"Warning: Task {task_id} has invalid status ({status}).",
                  file=sys.stderr)
            continue

        tasks.append({
            'task_id':    task_id,
            'source_id':  source_id,
            'target_id':  target_id,
            'package_id': package_id,
            'status':     status,
        })

    return tasks



def read_schedules(schedules_path: str, robot_ids: list, task_ids: list) -> list:
    """
    Read schedules from a file and skip invalid rows.

    Args:
        schedules_path: Path to the schedules CSV.
        robot_ids: List of valid robot IDs.
        task_ids: List of valid task IDs.

    Returns:
        list: A list of validated schedule dictionaries.
    """
    schedules = []

    with open(schedules_path, "r") as file:
        lines = file.readlines()

    for line in lines:
        values = [value.strip() for value in line.strip().split(",")]

        if len(values) < 3:
            continue

        schedule_id = values[0]
        robot_id = values[1]
        schedule_task_ids = values[2:]

        if not valid_id(schedule_id):
            print("Warning: Schedule " + schedule_id + " has invalid ID.", file=sys.stderr)
            continue

        if robot_id not in robot_ids:
            print("Warning: Schedule " + schedule_id + " has invalid robot ID.", file=sys.stderr)
            continue

        has_invalid_task = False
        for task_id in schedule_task_ids:
            if task_id not in task_ids:
                print("Warning: Schedule " + schedule_id + " has invalid task ID.", file=sys.stderr)
                has_invalid_task = True
                break

        if has_invalid_task:
            continue

        schedules.append({
            "schedule_id": schedule_id,
            "robot_id": robot_id,
            "task_ids": schedule_task_ids
        })

    return schedules


def read_distances(distances_path: str) -> list:
    """
    Read a distance matrix from a CSV file.

    Args:
        distances_path: Path to the distances CSV.

    Returns:
        list: A list of lists containing float distance values.
    """
    distances = []

    with open(distances_path, "r") as file:
        for line in file:
            row = [float(value.strip()) for value in line.strip().split(",")]
            distances.append(row)

    return distances
