def is_task_executable(task: dict, robots: list, destinations: list, packages: list) -> bool:
    """
    Return True if at least one robot can execute the given task.

    Args:
        task: A single task row dictionary.
        robots: Validated robots table.
        destinations: Validated destinations table.
        packages: Validated packages table.

    Returns:
        bool: True if the task is executable by any robot, False otherwise.
    """
    source_id  = task['source_id']
    target_id  = task['target_id']
    package_id = task['package_id']

    #Look up the zone for the source destination
    source_zone = next(
        (d['zone'] for d in destinations if d['destination_id'] == source_id),
        None
    )

    #Look up the zone for the target destination
    target_zone = next(
        (d['zone'] for d in destinations if d['destination_id'] == target_id),
        None
    )

    #Look up the package weight
    package_weight = next(
        (p['weight'] for p in packages if p['package_id'] == package_id),
        None
    )

    #if any reference is missing the task cannot be executed
    if source_zone is None or target_zone is None or package_weight is None:
        return False

    #robot must share the zone of both endpoints and be strong enough
    for robot in robots:
        if (robot['zone'] == source_zone
                and robot['zone'] == target_zone
                and robot['max_load'] >= package_weight):
            return True

    return False

def check_schedule(schedule: dict, distances: list, robots: list,
                   destinations: list, packages: list, tasks: list) -> list:
    """
    Check if a schedule is feasible and return the robot state after each trip.

    Args:
        schedule (dict): One schedule row dictionary.
        distances (list): Distance matrix.
        robots (list): Table of robots.
        destinations (list): Table of destinations.
        packages (list): Table of packages.
        tasks (list): Table of tasks.

    Returns:
        list: A list of state tuples if feasible, otherwise None.
    """
    speed = 15
    empty_battery_use = 1
    load_battery_use = 0.5

    robot = None
    for current_robot in robots:
        if current_robot["robot_id"] == schedule["robot_id"]:
            robot = current_robot

    if robot is None:
        return None

    battery_level = robot["battery_level"]
    max_load = robot["max_load"]
    robot_zone = robot["zone"]

    time_elapsed = 0
    total_distance = 0
    current_position = 0

    report = [(0, 0, 0, battery_level)]

    for task_id in schedule["task_ids"]:
        task = None
        for current_task in tasks:
            if current_task["task_id"] == task_id:
                task = current_task

        if task is None:
            return None

        package = None
        for current_package in packages:
            if current_package["package_id"] == task["package_id"]:
                package = current_package

        if package is None:
            return None

        package_weight = package["weight"]

        if package_weight > max_load:
            return None

        source_index = None
        target_index = None
        source_zone = None
        target_zone = None

        for index in range(len(destinations)):
            if destinations[index]["destination_id"] == task["source_id"]:
                source_index = index + 1
                source_zone = destinations[index]["zone"]

            if destinations[index]["destination_id"] == task["target_id"]:
                target_index = index + 1
                target_zone = destinations[index]["zone"]

        if source_index is None or target_index is None:
            return None

        if source_zone != robot_zone or target_zone != robot_zone:
            return None

        #travel without package to the pickup location
        distance_to_source = distances[current_position][source_index]
        battery_level -= distance_to_source * empty_battery_use
        if battery_level <= 0:
            return None

        time_elapsed += distance_to_source / speed
        total_distance += distance_to_source
        current_position = source_index
        report.append(
            (time_elapsed, total_distance, distances[0][current_position], battery_level)
        )

        #travel with package to the drop off location
        distance_to_target = distances[current_position][target_index]
        battery_used = distance_to_target * (
            empty_battery_use + load_battery_use * package_weight
        )
        battery_level -= battery_used
        if battery_level <= 0:
            return None

        time_elapsed += distance_to_target / speed
        total_distance += distance_to_target
        current_position = target_index
        report.append(
            (time_elapsed, total_distance, distances[0][current_position], battery_level)
        )

    #return to origin after all tasks are completed
    distance_to_origin = distances[current_position][0]
    battery_level -= distance_to_origin * empty_battery_use

    if battery_level < 0:
        return None

    time_elapsed += distance_to_origin / speed
    total_distance += distance_to_origin
    current_position = 0

    report.append((time_elapsed, total_distance, 0, battery_level))

    return report
