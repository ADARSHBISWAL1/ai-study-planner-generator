import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from datetime import datetime
from study_generator import StudyPlanGenerator
from models import StudyPlan
import json


console = Console()


def display_study_plan(plan: StudyPlan):
    """Display the study plan in a formatted way."""
    
    # Display goal information
    goal_panel = Panel(
        f"[bold blue]Goal:[/bold blue] {plan.goal.title}\n\n"
        f"[bold]Description:[/bold] {plan.goal.description}\n"
        f"[bold]Total Duration:[/bold] {plan.total_duration} hours\n"
        f"[bold]Created:[/bold] {plan.created_at.strftime('%Y-%m-%d %H:%M')}",
        title="📚 Study Plan Overview",
        border_style="blue"
    )
    console.print(goal_panel)
    console.print()
    
    # Display topics
    topics_table = Table(title="📖 Study Topics", show_header=True, header_style="bold magenta")
    topics_table.add_column("Topic", style="cyan", no_wrap=True)
    topics_table.add_column("Priority", style="yellow")
    topics_table.add_column("Hours", justify="right", style="green")
    topics_table.add_column("Resources", style="blue")
    
    for topic in plan.goal.topics:
        resources_str = ", ".join(topic.resources[:2])  # Show first 2 resources
        if len(topic.resources) > 2:
            resources_str += f" (+{len(topic.resources)-2} more)"
        
        priority_color = {"high": "red", "medium": "yellow", "low": "green"}.get(topic.priority, "white")
        
        topics_table.add_row(
            topic.name,
            f"[{priority_color}]{topic.priority}[/{priority_color}]",
            str(topic.estimated_hours),
            resources_str
        )
    
    console.print(topics_table)
    console.print()
    
    # Display study schedule
    schedule_table = Table(title="📅 Study Schedule (Next 4 Weeks)", show_header=True, header_style="bold cyan")
    schedule_table.add_column("Date", style="cyan")
    schedule_table.add_column("Day", style="yellow")
    schedule_table.add_column("Time", style="green")
    schedule_table.add_column("Topic", style="blue")
    schedule_table.add_column("Duration", justify="right", style="magenta")
    schedule_table.add_column("Activities", style="white")
    
    for session in plan.sessions[:14]:  # Show first 2 weeks
        activities_str = ", ".join(session.activities[:2])  # Show first 2 activities
        
        schedule_table.add_row(
            session.date,
            session.day,
            session.time_slot,
            session.topic,
            f"{session.duration} min",
            activities_str
        )
    
    console.print(schedule_table)
    
    if len(plan.sessions) > 14:
        console.print(f"[dim]... and {len(plan.sessions) - 14} more sessions[/dim]")


def save_plan_to_file(plan: StudyPlan, filename: str):
    """Save study plan to a JSON file."""
    plan_dict = plan.model_dump()
    plan_dict['created_at'] = plan.created_at.isoformat()
    
    with open(filename, 'w') as f:
        json.dump(plan_dict, f, indent=2)
    
    console.print(f"[green]✓ Study plan saved to {filename}[/green]")


@click.command()
@click.option('--goal-title', prompt='Study goal title', help='Title of your study goal')
@click.option('--goal-description', prompt='Study goal description', help='Description of what you want to achieve')
@click.option('--deadline', default='', help='Target completion date (YYYY-MM-DD)')
@click.option('--knowledge-level', default='beginner', help='Current knowledge level')
@click.option('--hours-per-day', default=2, type=int, help='Available study hours per day')
@click.option('--days-per-week', default=5, type=int, help='Study days per week')
@click.option('--output-file', default='study_plan.json', help='Output file for the study plan')
@click.option('--interactive', is_flag=True, help='Run in interactive mode')
def main(goal_title, goal_description, deadline, knowledge_level, hours_per_day, days_per_week, output_file, interactive):
    """AI Study Plan Generator - Create personalized study plans using AI."""
    
    console.print("[bold blue]🤖 AI Study Plan Generator[/bold blue]")
    console.print("=" * 50)
    
    if interactive:
        console.print("\n[bold]Interactive Mode[/bold]")
        
        # Get preferred study times
        console.print("\nAvailable study time slots:")
        console.print("1. Morning (6:00-10:00)")
        console.print("2. Afternoon (12:00-16:00)")
        console.print("3. Evening (18:00-22:00)")
        console.print("4. Night (22:00-02:00)")
        
        time_choice = Prompt.ask("Select your preferred time slots (comma separated, e.g., 1,3)", default="1,3")
        
        time_mapping = {
            "1": "Morning",
            "2": "Afternoon", 
            "3": "Evening",
            "4": "Night"
        }
        
        preferred_times = [time_mapping[choice.strip()] for choice in time_choice.split(",") if choice.strip() in time_mapping]
        
        # Confirm settings
        console.print(f"\n[bold]Your Settings:[/bold]")
        console.print(f"Goal: {goal_title}")
        console.print(f"Study hours per day: {hours_per_day}")
        console.print(f"Study days per week: {days_per_week}")
        console.print(f"Preferred times: {', '.join(preferred_times)}")
        
        if not Confirm.ask("\nProceed with these settings?"):
            console.print("[red]Cancelled.[/red]")
            return
    else:
        preferred_times = ["Morning", "Evening"]
    
    # Generate study plan with progress indicator
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        task1 = progress.add_task("Initializing AI generator...", total=None)
        generator = StudyPlanGenerator()
        progress.update(task1, description="Generating study topics...")
        
        task2 = progress.add_task("Creating personalized study plan...", total=None)
        plan = generator.create_study_plan(
            goal_title=goal_title,
            goal_description=goal_description,
            deadline=deadline if deadline else None,
            current_knowledge=knowledge_level,
            available_hours_per_day=hours_per_day,
            preferred_study_times=preferred_times,
            days_per_week=days_per_week
        )
        
        progress.update(task2, description="Finalizing plan...")
    
    console.print("\n[bold green]✓ Study plan generated successfully![/bold green]\n")
    
    # Display the plan
    display_study_plan(plan)
    
    # Save to file
    save_plan_to_file(plan, output_file)
    
    console.print(f"\n[bold]Next Steps:[/bold]")
    console.print(f"1. Review your study plan above")
    console.print(f"2. The plan has been saved to '{output_file}'")
    console.print(f"3. Start with your first session tomorrow!")
    console.print(f"\n[dim]Tip: Adjust the plan as needed and track your progress regularly.[/dim]")


if __name__ == "__main__":
    main()
