#!/usr/bin/env python3
"""
引典 - 古籍引文匹配系統
Flask Web 應用入口

安全警告：
- 此 Web 應用僅供本地演示使用
- 生產環境部署需要進行安全加固
"""
import os
import sys
import json
import uuid
import threading
import time
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

# 添加當前目錄到路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.project import Project, ProjectManager, ProjectStatus
from models.document import DocumentType
from core.pipeline import ProcessingPipeline, PipelineStage
from export.html_report import HTMLReportGenerator
from core.logging_config import get_logger

logger = get_logger("web_app")

app = Flask(__name__)
# 注意：此 SECRET_KEY 僅用於本地演示。生產環境需使用環境變量配置
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'yindian-secret-key-2024-local-demo')
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB

# 允許的文件擴展名
ALLOWED_EXTENSIONS = {'pdf'}
# PDF 文件的 magic number
PDF_MAGIC_NUMBER = b'%PDF-'

# 確保上傳目錄存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 任務持久化文件路徑
TASKS_FILE = os.path.join(os.path.dirname(__file__), 'tasks_state.json')
# 任務過期時間（24小時）
TASK_TTL_SECONDS = 24 * 60 * 60

# 全局任務狀態存儲
tasks = {}


def _is_valid_pdf(file_stream) -> bool:
    """
    驗證文件是否為有效的 PDF（通過 magic number）

    Args:
        file_stream: 文件流對象

    Returns:
        是否為有效 PDF
    """
    header = file_stream.read(5)
    file_stream.seek(0)  # 重置文件指針
    return header == PDF_MAGIC_NUMBER


def _allowed_file(filename: str) -> bool:
    """檢查文件擴展名是否允許"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def _load_tasks():
    """從文件加載任務狀態"""
    global tasks
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                saved_tasks = json.load(f)

            current_time = time.time()
            for task_id, task_data in saved_tasks.items():
                # 檢查任務是否過期
                created_at = task_data.get('created_at', 0)
                if current_time - created_at < TASK_TTL_SECONDS:
                    task = TaskStatus(task_id)
                    task.stage = task_data.get('stage', 'waiting')
                    task.progress = task_data.get('progress', 0)
                    task.total = task_data.get('total', 0)
                    task.message = task_data.get('message', '')
                    task.completed = task_data.get('completed', False)
                    task.error = task_data.get('error')
                    task.created_at = created_at
                    tasks[task_id] = task

            logger.info(f"已加載 {len(tasks)} 個任務狀態")
        except Exception as e:
            logger.error(f"加載任務狀態失敗: {e}")
            tasks = {}


def _save_tasks():
    """保存任務狀態到文件"""
    try:
        tasks_data = {}
        for task_id, task in tasks.items():
            tasks_data[task_id] = {
                'stage': task.stage,
                'progress': task.progress,
                'total': task.total,
                'message': task.message,
                'completed': task.completed,
                'error': task.error,
                'created_at': getattr(task, 'created_at', time.time()),
            }

        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(tasks_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"保存任務狀態失敗: {e}")


def _cleanup_expired_tasks():
    """清理過期任務"""
    global tasks
    current_time = time.time()
    expired_ids = []

    for task_id, task in tasks.items():
        created_at = getattr(task, 'created_at', 0)
        if current_time - created_at >= TASK_TTL_SECONDS:
            expired_ids.append(task_id)

    for task_id in expired_ids:
        del tasks[task_id]
        logger.info(f"清理過期任務: {task_id}")

    if expired_ids:
        _save_tasks()


class TaskStatus:
    """任務狀態類"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.stage = "waiting"
        self.progress = 0
        self.total = 0
        self.message = "等待開始"
        self.matches = []
        self.error = None
        self.completed = False
        self.project = None
        self.pipeline = None
        self.created_at = time.time()


# 啟動時加載任務狀態
_load_tasks()


@app.route('/')
def index():
    """主頁"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """處理文件上傳"""
    if 'file' not in request.files:
        return jsonify({'error': '沒有選擇文件'}), 400

    file = request.files['file']
    file_type = request.form.get('type', 'source')  # source 或 target

    if file.filename == '':
        return jsonify({'error': '沒有選擇文件'}), 400

    # 使用 secure_filename 清理文件名，防止路徑遍歷攻擊
    original_name = file.filename
    safe_name = secure_filename(file.filename)

    # 檢查擴展名
    if not _allowed_file(safe_name):
        return jsonify({'error': '只支持 PDF 文件'}), 400

    # 驗證 PDF magic number
    if not _is_valid_pdf(file.stream):
        return jsonify({'error': '文件不是有效的 PDF 格式'}), 400

    # 生成唯一文件名（使用安全的文件名）
    filename = f"{file_type}_{uuid.uuid4().hex[:8]}_{safe_name}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # 返回結果時不暴露服務器絕對路徑
    return jsonify({
        'success': True,
        'filename': filename,
        'type': file_type,
        'original_name': original_name
    })


@app.route('/api/start', methods=['POST'])
def start_processing():
    """開始處理任務"""
    data = request.json
    source_files = data.get('source_files', [])
    target_files = data.get('target_files', [])

    if not source_files:
        return jsonify({'error': '請上傳原書 PDF'}), 400

    if not target_files:
        return jsonify({'error': '請上傳古籍庫 PDF'}), 400

    # 清理過期任務
    _cleanup_expired_tasks()

    # 創建任務
    task_id = uuid.uuid4().hex
    task = TaskStatus(task_id)
    tasks[task_id] = task

    # 持久化任務狀態
    _save_tasks()

    # 在後台線程執行處理
    thread = threading.Thread(
        target=run_pipeline,
        args=(task_id, source_files, target_files)
    )
    thread.daemon = True
    thread.start()

    return jsonify({
        'success': True,
        'task_id': task_id
    })


def run_pipeline(task_id: str, source_files: list, target_files: list):
    """運行處理流水線"""
    task = tasks.get(task_id)
    if not task:
        return

    try:
        # 創建項目
        project_name = f"web_project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        project_manager = ProjectManager()
        project = project_manager.create_project(
            project_name,
            os.path.join(app.config['UPLOAD_FOLDER'], 'projects')
        )
        task.project = project

        # 創建處理流水線
        pipeline = ProcessingPipeline(
            project,
            ocr_engine="paddle",
            ocr_workers=2
        )
        task.pipeline = pipeline

        # 設置進度回調
        def progress_callback(stage, current, total, message):
            task.stage = stage
            task.progress = current
            task.total = total
            task.message = message

        def stage_callback(stage: PipelineStage):
            stage_names = {
                PipelineStage.EXTRACT: "提取頁面",
                PipelineStage.OCR: "OCR識別",
                PipelineStage.INDEX: "構建索引",
                PipelineStage.MATCH: "文本匹配",
                PipelineStage.COMPLETE: "處理完成"
            }
            task.stage = stage_names.get(stage, str(stage))

        def match_callback(match_dict):
            # 限制實時匹配數量
            if len(task.matches) < 100:
                task.matches.append(match_dict)

        pipeline.set_progress_callback(progress_callback)
        pipeline.set_stage_callback(stage_callback)
        pipeline.set_match_callback(match_callback)

        # 添加文檔
        task.message = "正在添加文檔..."
        for f in source_files:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], f['filename'])
            if os.path.exists(filepath):
                pipeline.add_document(filepath, DocumentType.SOURCE)

        for f in target_files:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], f['filename'])
            if os.path.exists(filepath):
                pipeline.add_document(filepath, DocumentType.TARGET)

        # 運行完整流水線
        success = pipeline.run_full_pipeline()

        if success:
            task.completed = True
            task.message = "處理完成！"
            task.stage = "completed"

            # 生成報告
            try:
                html_generator = HTMLReportGenerator(project)
                report_path = html_generator.generate()
                task.report_path = report_path
            except Exception as e:
                logger.error(f"報告生成失敗: {e}")
                task.report_path = None
        else:
            task.error = "處理被取消"
            task.stage = "cancelled"

    except Exception as e:
        task.error = str(e)
        task.stage = "error"
        task.message = f"錯誤: {str(e)}"


@app.route('/api/status/<task_id>')
def get_status(task_id):
    """獲取任務狀態"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': '任務不存在'}), 404

    return jsonify({
        'task_id': task_id,
        'stage': task.stage,
        'progress': task.progress,
        'total': task.total,
        'message': task.message,
        'completed': task.completed,
        'error': task.error,
        'matches_count': len(task.matches),
        'recent_matches': task.matches[-10:] if task.matches else []
    })


@app.route('/api/cancel/<task_id>', methods=['POST'])
def cancel_task(task_id):
    """取消任務"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': '任務不存在'}), 404

    if task.pipeline:
        task.pipeline.cancel()

    return jsonify({'success': True})


@app.route('/api/results/<task_id>')
def get_results(task_id):
    """獲取匹配結果"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': '任務不存在'}), 404

    if not task.completed:
        return jsonify({'error': '任務尚未完成'}), 400

    # 從數據庫讀取完整結果
    if task.project:
        from models.match_result import MatchResultManager
        match_manager = MatchResultManager(task.project.db_path)
        matches = match_manager.get_all_matches()

        return jsonify({
            'task_id': task_id,
            'total_matches': len(matches),
            'matches': [m.to_dict() for m in matches[:200]],  # 限制返回數量
            'report_available': hasattr(task, 'report_path') and task.report_path is not None
        })

    return jsonify({'matches': task.matches})


@app.route('/api/report/<task_id>')
def get_report(task_id):
    """獲取 HTML 報告"""
    task = tasks.get(task_id)
    if not task or not hasattr(task, 'report_path') or not task.report_path:
        return jsonify({'error': '報告不存在'}), 404

    directory = os.path.dirname(task.report_path)
    filename = os.path.basename(task.report_path)
    return send_from_directory(directory, filename)


@app.route('/static/<path:filename>')
def serve_static(filename):
    """提供靜態文件"""
    return send_from_directory('static', filename)


if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info("引典 - 古籍引文匹配系統")
    logger.info("Web 版本啟動中...")
    logger.info("=" * 50)
    logger.info("請在瀏覽器中訪問: http://127.0.0.1:8080")
    # 安全警告：debug=True 僅用於本地開發和演示
    # 生產環境部署時必須設置 debug=False 並使用 WSGI 服務器（如 gunicorn）
    app.run(host='0.0.0.0', port=8080, debug=True)
