from flask import Flask, jsonify, request, render_template
import threading
import time
from datetime import datetime
from tasks import create_task, get_task_info, TASK_TYPES, TASK_PRIORITIES

app = Flask(__name__)

task_store = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tasks', methods=['POST'])
def submit_task():
    data = request.get_json()
    task_type = data.get('task_type')
    name = data.get('name')
    duration = data.get('duration')
    priority = data.get('priority', 'medium')
    
    if not task_type or not name:
        return jsonify({'error': 'task_type and name are required'}), 400
    
    task_id = create_task(task_type, name, duration, priority)
    task_store[task_id] = {
        'task_id': task_id,
        'task_type': task_type,
        'task_name': name,
        'duration': duration,
        'priority': priority,
        'start_time': time.time(),
    }
    
    return jsonify({
        'task_id': task_id,
        'message': '任务已提交',
    }), 202

@app.route('/api/tasks/<task_id>', methods=['GET'])
def get_task_status(task_id):
    info = get_task_info(task_id)
    if task_id in task_store:
        info['start_time'] = task_store[task_id]['start_time']
        info['priority'] = task_store[task_id].get('priority', 'medium')
    return jsonify(info)

@app.route('/api/tasks', methods=['GET'])
def list_tasks():
    priority_filter = request.args.get('priority', None)
    state_filter = request.args.get('state', None)
    type_filter = request.args.get('type', None)
    
    results = []
    for task_id in task_store:
        info = get_task_info(task_id)
        info['start_time'] = task_store[task_id]['start_time']
        info['priority'] = task_store[task_id].get('priority', 'medium')
        
        if priority_filter and info.get('priority') != priority_filter:
            continue
        if state_filter and info.get('state') != state_filter:
            continue
        if type_filter and info.get('task_type') != type_filter:
            continue
            
        results.append(info)
    return jsonify(results)

@app.route('/api/tasks/types', methods=['GET'])
def get_task_types():
    return jsonify(TASK_TYPES)

@app.route('/api/tasks/priorities', methods=['GET'])
def get_task_priorities():
    return jsonify(TASK_PRIORITIES)

@app.route('/api/tasks/batch', methods=['POST'])
def submit_batch_tasks():
    data = request.get_json()
    tasks = data.get('tasks', [])
    results = []
    
    for task_data in tasks:
        task_type = task_data.get('task_type')
        name = task_data.get('name')
        duration = task_data.get('duration')
        priority = task_data.get('priority', 'medium')
        
        if task_type and name:
            task_id = create_task(task_type, name, duration, priority)
            task_store[task_id] = {
                'task_id': task_id,
                'task_type': task_type,
                'task_name': name,
                'duration': duration,
                'priority': priority,
                'start_time': time.time(),
            }
            results.append({
                'task_id': task_id,
                'task_name': name,
                'task_type': task_type,
                'priority': priority,
            })
    
    return jsonify({
        'submitted': len(results),
        'tasks': results,
    }), 202

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
