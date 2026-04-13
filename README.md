# AI Study Plan Generator 🤖

A Python application that generates personalized study plans using AI. Create structured learning schedules tailored to your goals, availability, and knowledge level.

## Features

- 🎯 **AI-Powered Topic Generation**: Uses OpenAI to break down goals into structured learning topics
- 📅 **Smart Scheduling**: Creates personalized study schedules based on your availability
- 🎨 **Beautiful CLI Interface**: Rich, colorful terminal output with tables and progress indicators
- 💾 **Export Plans**: Save study plans as JSON files
- 🔄 **Fallback Mode**: Works without API key using sample data for testing
- ⚙️ **Customizable**: Configure study hours, days per week, and preferred time slots

## Installation

1. Clone or download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your OpenAI API key (optional - fallback mode works without it):
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

### Basic Usage

```bash
python cli.py --goal-title "Learn Python Programming" --goal-description "I want to learn Python programming from scratch to be able to build web applications and automate tasks" --knowledge-level "beginner" --hours-per-day 2 --days-per-week 5
```

### Interactive Mode

```bash
python cli.py --interactive
```

### Command Line Options

- `--goal-title`: Title of your study goal
- `--goal-description`: Description of what you want to achieve
- `--deadline`: Target completion date (YYYY-MM-DD)
- `--knowledge-level`: Current knowledge level (beginner, intermediate, advanced)
- `--hours-per-day`: Available study hours per day
- `--days-per-week`: Study days per week
- `--output-file`: Output file for the study plan (default: study_plan.json)
- `--interactive`: Run in interactive mode with guided setup

## Example Output

The application generates:
- **Study Topics**: Prioritized learning topics with time estimates and resources
- **Study Schedule**: 4-week calendar with specific sessions and activities
- **Total Duration**: Overall time commitment required
- **JSON Export**: Save your plan for future reference

## Project Structure

```
ai-plan-study-generator/
├── cli.py              # Command-line interface
├── study_generator.py  # Core AI logic and plan generation
├── models.py           # Data models using Pydantic
├── config.py           # Configuration settings
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
└── README.md          # This file
```

## Dependencies

- `openai`: AI API integration
- `click`: Command-line interface framework
- `rich`: Beautiful terminal output
- `pydantic`: Data validation and settings
- `python-dotenv`: Environment variable management
- `pydantic-settings`: Enhanced settings management

## How It Works

1. **Input**: Provide your learning goal and preferences
2. **AI Analysis**: OpenAI analyzes your goal and generates relevant topics
3. **Scheduling**: Creates a 4-week study schedule based on your availability
4. **Output**: Displays a beautiful, organized study plan

## Fallback Mode

If you don't have an OpenAI API key, the application automatically uses sample data for common learning goals like Python programming, allowing you to test all features.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this project!

## License

This project is open source and available under the MIT License.
