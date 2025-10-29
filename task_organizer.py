import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field
from enum import Enum

class Priority(Enum):
    HIGH = 3
    MEDIUM = 2
    LOW = 1

class Status(Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"
    OVERDUE = "Overdue"

@dataclass
class Task:
    id: int
    title: str
    description: str
    priority: Priority
    category: str
    deadline: str  # Format: YYYY-MM-DD
    status: Status = Status.PENDING
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    completed_at: Optional[str] = None
    frequency: int = 1  # How often this task occurs (1 for one-time)
    last_completed: Optional[str] = None
    times_completed: int = 0

class TaskOrganizer:
    def __init__(self, data_file: str = "tasks.json"):
        self.data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), data_file)
        self.tasks: Dict[int, Task] = {}
        self.load_tasks()
        self.next_id = max(self.tasks.keys(), default=0) + 1

    def load_tasks(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    tasks_data = json.load(f)
                    for task_id, task_data in tasks_data.items():
                        task_data['priority'] = Priority[task_data['priority']]
                        task_data['status'] = Status(task_data['status'])
                        if task_data['completed_at'] is None:
                            task_data['completed_at'] = None
                        if task_data['last_completed'] is None:
                            task_data['last_completed'] = None
                        self.tasks[int(task_id)] = Task(**task_data)
            except (json.JSONDecodeError, KeyError, ValueError):
                self.tasks = {}
        else:
            self.tasks = {}

    def save_tasks(self):
        with open(self.data_file, 'w') as f:
            json.dump(
                {str(task_id): {k: v.value if isinstance(v, (Priority, Status)) else v 
                              for k, v in asdict(task).items()}
                 for task_id, task in self.tasks.items()},
                f, indent=2
            )

    def add_task(self, title: str, description: str, priority: Priority, 
                 category: str, deadline: str, frequency: int = 1) -> Task:
        task = Task(
            id=self.next_id,
            title=title,
            description=description,
            priority=priority,
            category=category,
            deadline=deadline,
            frequency=frequency
        )
        self.tasks[self.next_id] = task
        self.next_id += 1
        self.save_tasks()
        return task

    def complete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.status = Status.COMPLETED
            task.completed_at = datetime.now().strftime("%Y-%m-%d")
            task.last_completed = task.completed_at
            task.times_completed += 1
            
            # If it's a recurring task, create a new instance for the next occurrence
            if task.frequency > 1:
                new_deadline = (datetime.strptime(task.deadline, "%Y-%m-%d") + 
                              datetime.timedelta(days=task.frequency)).strftime("%Y-%m-%d")
                self.add_task(
                    title=task.title,
                    description=task.description,
                    priority=task.priority,
                    category=task.category,
                    deadline=new_deadline,
                    frequency=task.frequency
                )
            
            self.save_tasks()
            return True
        return False

    def get_task(self, task_id: int) -> Optional[Task]:
        return self.tasks.get(task_id)

    def delete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.save_tasks()
            return True
        return False

    def get_next_task(self) -> Optional[Task]:
        if not self.tasks:
            return None

        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        
        # Calculate scores for each task
        scored_tasks = []
        for task in self.tasks.values():
            if task.status == Status.COMPLETED:
                continue
                
            score = 0
            
            # Priority score (higher priority = higher score)
            score += task.priority.value * 10
            
            # Deadline score (closer deadline = higher score)
            try:
                deadline = datetime.strptime(task.deadline, "%Y-%m-%d")
                days_until_deadline = (deadline - now).days
                if days_until_deadline < 0:
                    task.status = Status.OVERDUE
                    score += 20  # Overdue tasks get high priority
                else:
                    score += max(0, 10 - days_until_deadline)  # Closer to deadline = higher score
            except ValueError:
                pass  # Invalid date format
            
            # Frequency score (if it's a recurring task that's due)
            if task.frequency > 1 and task.last_completed:
                last_completed = datetime.strptime(task.last_completed, "%Y-%m-%d")
                days_since_last = (now - last_completed).days
                if days_since_last >= task.frequency:
                    score += 15  # Recurring task is due
            
            scored_tasks.append((score, task))
        
        if not scored_tasks:
            return None
            
        # Return task with highest score
        scored_tasks.sort(reverse=True, key=lambda x: x[0])
        return scored_tasks[0][1]

    def list_tasks(self, status: Optional[Status] = None) -> List[Task]:
        if status is None:
            return list(self.tasks.values())
        return [task for task in self.tasks.values() if task.status == status]

def print_task(task: Task):
    print(f"\n[Task #{task.id}] {task.title}")
    print(f"  Description: {task.description}")
    print(f"  Priority: {task.priority.name} ({task.priority.value})")
    print(f"  Category: {task.category}")
    print(f"  Deadline: {task.deadline}")
    print(f"  Status: {task.status.value}")
    if task.completed_at:
        print(f"  Completed at: {task.completed_at}")
    if task.frequency > 1:
        print(f"  Recurring: every {task.frequency} days")
        if task.last_completed:
            print(f"  Last completed: {task.last_completed}")
    print("-" * 40)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_valid_date(prompt: str) -> str:
    while True:
        date_str = input(prompt).strip()
        try:
            # Validate date format (YYYY-MM-DD)
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD format.")

def main():
    organizer = TaskOrganizer()
    
    while True:
        clear_screen()
        print("\n=== Smart Task Organizer ===")
        print("1. Add Task")
        print("2. List All Tasks")
        print("3. List Pending Tasks")
        print("4. Mark Task as Completed")
        print("5. Delete Task")
        print("6. Get Next Task Suggestion")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            clear_screen()
            print("\nAdd New Task")
            title = input("Title: ").strip()
            description = input("Description: ").strip()
            
            while True:
                print("\nPriority:")
                print("1. High")
                print("2. Medium")
                print("3. Low")
                priority_choice = input("Select priority (1-3): ").strip()
                if priority_choice in ["1", "2", "3"]:
                    break
                print("Invalid choice. Please select 1, 2, or 3.")
            
            priority_map = {"1": Priority.HIGH, "2": Priority.MEDIUM, "3": Priority.LOW}
            priority = priority_map[priority_choice]
            
            category = input("\nCategory: ").strip()
            deadline = get_valid_date("\nDeadline (YYYY-MM-DD): ")
            
            is_recurring = input("\nIs this a recurring task? (y/n): ").lower() == 'y'
            frequency = 1
            if is_recurring:
                while True:
                    try:
                        frequency = int(input("How often does this task repeat (in days)? ").strip())
                        if frequency > 0:
                            break
                        print("Please enter a positive number.")
                    except ValueError:
                        print("Please enter a valid number.")
            
            task = organizer.add_task(
                title=title,
                description=description,
                priority=priority,
                category=category,
                deadline=deadline,
                frequency=frequency
            )
            input("\nTask added successfully! Press Enter to continue...")
            
        elif choice == "2":
            clear_screen()
            tasks = organizer.list_tasks()
            if not tasks:
                print("\nNo tasks found.")
            else:
                print(f"\nAll Tasks ({len(tasks)}):")
                for task in tasks:
                    print_task(task)
            input("\nPress Enter to continue...")
                    
        elif choice == "3":
            clear_screen()
            tasks = organizer.list_tasks(Status.PENDING)
            if not tasks:
                print("\nNo pending tasks.")
            else:
                print(f"\nPending Tasks ({len(tasks)}):")
                for task in tasks:
                    print_task(task)
            input("\nPress Enter to continue...")
                    
        elif choice == "4":
            clear_screen()
            print("\nMark Task as Completed")
            task_id = input("Enter task ID: ").strip()
            try:
                task_id = int(task_id)
                task = organizer.get_task(task_id)
                if task:
                    if task.status == Status.COMPLETED:
                        print(f"Task {task_id} is already marked as completed.")
                    else:
                        if organizer.complete_task(task_id):
                            print(f"Task {task_id} marked as completed.")
                        else:
                            print(f"Error marking task {task_id} as completed.")
                else:
                    print(f"Task {task_id} not found.")
            except ValueError:
                print("Invalid task ID. Please enter a number.")
            input("\nPress Enter to continue...")
                
        elif choice == "5":
            clear_screen()
            print("\nDelete Task")
            task_id = input("Enter task ID to delete: ").strip()
            try:
                task_id = int(task_id)
                if organizer.delete_task(task_id):
                    print(f"Task {task_id} deleted successfully.")
                else:
                    print(f"Task {task_id} not found.")
            except ValueError:
                print("Invalid task ID. Please enter a number.")
            input("\nPress Enter to continue...")
                
        elif choice == "6":
            clear_screen()
            next_task = organizer.get_next_task()
            if next_task:
                print("\n⭐ Recommended Next Task:")
                print_task(next_task)
                
                # Show why this task was recommended
                now = datetime.now()
                try:
                    deadline = datetime.strptime(next_task.deadline, "%Y-%m-%d")
                    days_until_deadline = (deadline - now).days
                    if days_until_deadline < 0:
                        print("\nThis task is OVERDUE!")
                    elif days_until_deadline == 0:
                        print("\nThis task is due TODAY!")
                    elif days_until_deadline <= 2:
                        print(f"\nThis task is due in {days_until_deadline} days!")
                except ValueError:
                    pass
                    
                if next_task.frequency > 1 and next_task.last_completed:
                    last_completed = datetime.strptime(next_task.last_completed, "%Y-%m-%d")
                    days_since_last = (now - last_completed).days
                    if days_since_last >= next_task.frequency:
                        print(f"\nThis recurring task is due (last completed {days_since_last} days ago).")
                
                print(f"\nPriority: {next_task.priority.name} (Weight: {next_task.priority.value * 10})")
            else:
                print("\nNo tasks to suggest. Add some tasks first!")
            input("\nPress Enter to continue...")
                
        elif choice == "7":
            print("\nGoodbye!")
            break
            
        else:
            print("\nInvalid choice. Please try again.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram terminated by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        input("Press Enter to exit...")
