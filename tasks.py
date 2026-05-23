import time
import random
from celery_config import celery

TASK_TYPES = {
    'data_processing': '数据处理',
    'file_conversion': '文件转换',
    'model_training': '模型训练',
    'report_generation': '报表生成',
    'image_annotation': '图像标注',
}

TASK_PRIORITIES = {
    'low': '低',
    'medium': '中',
    'high': '高',
    'urgent': '紧急',
}

CELERY_PRIORITY_MAP = {
    'low': 0,
    'medium': 5,
    'high': 8,
    'urgent': 10,
}

@celery.task(bind=True)
def process_task(self, task_type, name, duration=None, priority='medium'):
    if duration is None:
        duration = random.randint(5, 30)
    
    self.update_state(
        state='STARTED',
        meta={
            'task_type': task_type,
            'task_name': name,
            'progress': 0,
            'duration': duration,
            'priority': priority,
        }
    )
    
    steps = 10
    for i in range(steps):
        time.sleep(duration / steps)
        progress = (i + 1) * 10
        self.update_state(
            state='PROGRESS',
            meta={
                'task_type': task_type,
                'task_name': name,
                'progress': progress,
                'duration': duration,
                'priority': priority,
            }
        )
    
    return {
        'task_type': task_type,
        'task_name': name,
        'progress': 100,
        'duration': duration,
        'priority': priority,
        'result': f'{name} 执行完成',
    }

def create_task(task_type, name, duration=None, priority='medium'):
    celery_priority = CELERY_PRIORITY_MAP.get(priority, 5)
    task = process_task.apply_async(
        args=[task_type, name, duration, priority],
        priority=celery_priority
    )
    return task.id

def get_task_info(task_id):
    task = process_task.AsyncResult(task_id)
    info = {
        'task_id': task_id,
        'state': task.state,
    }
    
    if task.state == 'PENDING':
        info.update({
            'status': '等待中',
            'progress': 0,
            'task_name': '未知任务',
            'task_type': 'unknown',
            'priority': 'medium',
        })
    elif task.state == 'FAILURE':
        info.update({
            'status': '失败',
            'progress': 0,
            'error': str(task.info),
            'priority': 'medium',
        })
    else:
        meta = task.info
        info.update({
            'status': get_status_text(task.state),
            'progress': meta.get('progress', 0),
            'task_name': meta.get('task_name', ''),
            'task_type': meta.get('task_type', 'unknown'),
            'priority': meta.get('priority', 'medium'),
            'duration': meta.get('duration', 0),
            'result': meta.get('result', '') if task.state == 'SUCCESS' else None,
        })
    
    return info

def get_status_text(state):
    status_map = {
        'PENDING': '等待中',
        'STARTED': '开始执行',
        'PROGRESS': '执行中',
        'SUCCESS': '完成',
        'FAILURE': '失败',
        'RETRY': '重试中',
        'REVOKED': '已取消',
    }
    return status_map.get(state, state)
