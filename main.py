import sys

from reader import (
    read_robots,
    read_destinations,
    read_packages,
    read_tasks,
    read_schedules,
    read_distances
)
from tasker import is_task_executable, check_schedule

def write_feasibility_report(report_path, tasks, results, schedules, schedule_report):
    """
    Write task and schedule feasibility results to a report file.

    Args:
        report_path: File path where the report will be saved.
        tasks: List of task dictionaries.
        results: List of task feasibility results (booleans).
        schedules: List of schedule dictionaries.
        schedule_report: List of schedule feasibility results.

    Returns:
        None
    """
    executable_count = 0
    non_executable_count = 0

    with open(report_path, "w") as file:
        file.write("Task Feasibility Report\n\n")

        for task, is_executable in zip(tasks, results):
            if is_executable:
                file.write(task["task_id"] + ": executable\n")
                executable_count += 1
            else:
                file.write(task["task_id"] + ": not executable\n")
                non_executable_count += 1

        file.write("\n")
        file.write("Executable tasks: " + str(executable_count) + "\n")
        file.write("Non-executable tasks: " + str(non_executable_count) + "\n")

        file.write("\nSchedule feasibility\n\n")

        for schedule, schedule_result in zip(schedules, schedule_report):
            schedule_id = schedule["schedule_id"]

            if schedule_result is None:
                file.write(schedule_id + ": Infeasible\n")
            else:
                robot_id = schedule["robot_id"]
                final_state = schedule_result[-1]

                time_elapsed = final_state[0]
                distance_covered = final_state[1]
                battery_remaining = final_state[3]

                file.write(
                    schedule_id + ": Robot " + robot_id
                    + " completed schedule in " + f"{time_elapsed:.2f}"
                    + " hours and covered " + f"{distance_covered:.2f}"
                    + " km. Battery remaining " + f"{battery_remaining:.2f}"
                    + "%.\n")


def main(
    robots_path,
    destinations_path,
    packages_path,
    tasks_path,
    schedules_path,
    distances_path,
    report_path
):
    """
    Run the full delivery scheduling program.

    Args:
        robots_path: File path to the robots CSV file.
        destinations_path: File path to the destinations CSV file.
        packages_path: File path to the packages CSV file.
        tasks_path: File path to the tasks CSV file.
        schedules_path: File path to the schedules CSV file.
        distances_path: File path to the distances CSV file.
        report_path: File path where the report will be saved.

    Returns:
        None
    """
    #Read and validate the main data files first.
    robots = read_robots(robots_path)
    destinations = read_destinations(destinations_path)
    packages = read_packages(packages_path)

    #These ID lists are needed to validate tasks and schedules.
    destination_ids = []
    for destination in destinations:
        destination_ids.append(destination["destination_id"])

    package_ids = []
    for package in packages:
        package_ids.append(package["package_id"])

    tasks = read_tasks(tasks_path, destination_ids, package_ids)

    task_ids = []
    for task in tasks:
        task_ids.append(task["task_id"])

    robot_ids = []
    for robot in robots:
        robot_ids.append(robot["robot_id"])

    schedules = read_schedules(schedules_path, robot_ids, task_ids)
    distances = read_distances(distances_path)

    #Check whether each individual task can be completed.
    results = []
    for task in tasks:
        result = is_task_executable(task, robots, destinations, packages)
        results.append(result)

    #Check whether each full schedule can be completed.
    schedule_report = []
    for schedule in schedules:
        result = check_schedule(
            schedule,
            distances,
            robots,
            destinations,
            packages,
            tasks
        )
        schedule_report.append(result)

    write_feasibility_report(
        report_path,
        tasks,
        results,
        schedules,
        schedule_report
    )


if __name__ == "__main__":
    if len(sys.argv) != 8:
        print("Usage: python main.py <robots> <destinations> <packages> <tasks> <schedules> <distances> <report>",file=sys.stderr)
        sys.exit(1)

    main(*sys.argv[1:])
