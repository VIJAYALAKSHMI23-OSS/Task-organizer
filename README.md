# Smart Task Organizer

A command-line based smart to-do manager that learns your habits and prioritizes your daily tasks based on frequency and deadlines.

## Features

- Add, edit, delete, or mark tasks as completed
- Each task has priority, deadline, and category
- Smart task suggestions based on multiple factors:
  - Task priority (High/Medium/Low)
  - Proximity to deadline
  - Whether the task is overdue
  - For recurring tasks, time since last completion
- Data persistence (saved to JSON file)
- Simple and intuitive command-line interface

## Installation

1. Make sure you have Python 3.6 or higher installed on your system.
2. Download or clone this repository.
3. Navigate to the project directory.

## Usage

Run the application using Python:

```bash
python task_organizer.py
```

### Main Menu Options

1. **Add Task**: Create a new task with title, description, priority, category, and deadline.
2. **List All Tasks**: View all tasks, including completed and pending ones.
3. **List Pending Tasks**: View only tasks that are not yet completed.
4. **Mark Task as Completed**: Mark a task as completed by its ID.
5. **Delete Task**: Remove a task by its ID.
6. **Get Next Task Suggestion**: Get a smart suggestion for which task to work on next.
7. **Exit**: Close the application.

### Task Priority

- **High (3)**: Important and urgent tasks
- **Medium (2)**: Important but not urgent tasks
- **Low (1)**: Less critical tasks

### Recurring Tasks

When adding a task, you can mark it as recurring. For example, a task that needs to be done every 7 days. The system will automatically create a new instance of the task when you complete the current one.

## Data Storage

All tasks are stored in a `tasks.json` file in the same directory as the script. This file is automatically created when you add your first task.

## Requirements

- Python 3.6+
- No external dependencies required (uses only standard library modules)

## License

This project is open source and available under the MIT License.
