from flask import Flask, render_template, request, jsonify, send_file
from study_generator import StudyPlanGenerator
from models import StudyPlan
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configure Flask app
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/plans'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/generate_plan', methods=['POST'])
def generate_plan():
    """Generate a study plan based on user input."""
    try:
        # Get form data
        data = request.get_json()
        
        goal_title = data.get('goal_title')
        goal_description = data.get('goal_description')
        deadline = data.get('deadline')
        knowledge_level = data.get('knowledge_level', 'beginner')
        hours_per_day = int(data.get('hours_per_day', 2))
        days_per_week = int(data.get('days_per_week', 5))
        preferred_times = data.get('preferred_times', ['Morning', 'Evening'])
        
        # Generate study plan
        generator = StudyPlanGenerator()
        plan = generator.create_study_plan(
            goal_title=goal_title,
            goal_description=goal_description,
            deadline=deadline if deadline else None,
            current_knowledge=knowledge_level,
            available_hours_per_day=hours_per_day,
            preferred_study_times=preferred_times,
            days_per_week=days_per_week
        )
        
        # Convert plan to dictionary for JSON response
        plan_dict = plan.model_dump()
        plan_dict['created_at'] = plan.created_at.isoformat()
        
        # Save plan to file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"study_plan_{timestamp}.json"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w') as f:
            json.dump(plan_dict, f, indent=2)
        
        return jsonify({
            'success': True,
            'plan': plan_dict,
            'filename': filename
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/download_plan/<filename>')
def download_plan(filename):
    """Download a study plan file."""
    try:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route('/api/sample_goals')
def sample_goals():
    """Return sample study goals for inspiration."""
    goals = [
        {
            'title': 'Learn Python Programming',
            'description': 'Master Python programming from basics to advanced concepts including web development and data analysis'
        },
        {
            'title': 'Become a Web Developer',
            'description': 'Learn HTML, CSS, JavaScript, and modern frameworks to build responsive web applications'
        },
        {
            'title': 'Master Data Science',
            'description': 'Learn statistics, machine learning, and data visualization tools to become a data scientist'
        },
        {
            'title': 'Learn Machine Learning',
            'description': 'Understand ML algorithms, deep learning, and AI concepts to build intelligent systems'
        },
        {
            'title': 'Become a DevOps Engineer',
            'description': 'Learn cloud computing, containerization, CI/CD pipelines, and infrastructure as code'
        }
    ]
    return jsonify(goals)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
