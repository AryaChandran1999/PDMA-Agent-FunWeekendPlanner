# Weekend Activity Planner 🎯

A smart AI-powered assistant that helps you plan your perfect weekend activities based on your location, budget, and preferences.

## What Does It Do? 🤔

This application is your personal weekend activity planner. Just tell it:
- Where you are
- How much you want to spend
- What kind of activities you enjoy

And it will create a detailed plan for your weekend, including:
- Activity recommendations
- Cost estimates
- Timing and schedules
- Required preparations
- Backup plans
- Important tips and advice

## Getting Started 🚀

### Prerequisites

- Python 3.10 or higher
- Git (for cloning the repository)
- uv (install with `pip install uv`)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Assignment6
   ```

2. Create and activate a virtual environment with uv:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   uv sync
   ```

### Running the Planner

1. Activate your virtual environment (if not already activated):
   ```bash
   source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate
   ```

2. Run the planner:
   ```bash
   uv run main.py
   ```

3. Follow the prompt and enter your preferences when asked!

## How It Works 🔄

The planner follows a 7-step process to create your perfect weekend plan:

1. **User Input** 📝
   - Takes your requirements in plain English
   - Example: "Plan an adventurous trip in Bangalore under the budget of 3000"

2. **Fact Extraction** 🔍
   - Analyzes your input
   - Identifies key information like location, budget, and preferences

3. **Decision Making** 🤔
   - Selects the best activity based on your requirements
   - Considers factors like budget constraints and location

4. **Decision Evaluation** ✅
   - Validates if the chosen activity meets all your requirements
   - Ensures the plan is feasible

5. **Plan Generation** 📋
   - Creates a detailed plan for the chosen activity
   - Includes timings, costs, and requirements

6. **Plan Evaluation** 🎯
   - Double-checks if the plan is complete and practical
   - Ensures all necessary details are included

7. **Final Plan Presentation** 🎉
   - Shows you the complete plan in an easy-to-read format
   - Includes all necessary details for your activity

## Features ✨

- 🗣️ Natural Language Understanding: Just type what you want in plain English
- 💰 Budget-Aware Planning: Respects your budget constraints
- 📍 Location-Based Recommendations: Suggests activities based on your location
- ⏰ Time-Sensitive Planning: Considers time constraints and operating hours
- 🔄 Backup Plans: Includes alternative options for unexpected situations
- 📝 Detailed Instructions: Provides comprehensive preparation guidelines
- 💡 Smart Suggestions: Recommends complementary activities and tips

## File Structure 📁

- `main.py`: Entry point of the application
- `perception.py`: Handles understanding user input
- `decision.py`: Makes activity choices based on requirements
- `action.py`: Generates detailed activity plans
- `evaluate.py`: Validates decisions and plans
- `memory.py`: Stores and manages user preferences
- `llm_utils.py`: Handles AI language model interactions

## Troubleshooting 🔧

### Common Issues and Solutions

1. **Import Errors**
   - Make sure you've activated the virtual environment
   - Verify all dependencies are installed: `uv sync`

2. **Python Version Error**
   - Ensure you're using Python 3.10 or higher
   - Check your version: `uv run -c "import sys; print(sys.version)"`

3. **Environment Setup Issues**
   - Delete the `.venv` folder
   - Run `uv venv` to create a new virtual environment
   - Run `uv sync` to reinstall dependencies

