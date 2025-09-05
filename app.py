"""
Python学习冒险系统 - Flask主应用
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import shutil
from datetime import datetime

from config import Config
from utils.code_executor import CodeExecutor
from utils.progress_manager import ProgressManager

# 创建Flask应用
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# 初始化配置
Config.init_app(app)

# 初始化组件
code_executor = CodeExecutor(
    timeout=app.config['CODE_EXECUTION_TIMEOUT'],
    max_memory=app.config['MAX_MEMORY_USAGE']
)
progress_manager = ProgressManager(
    os.path.join(app.config['DATA_DIR'], 'progress.json')
)

def load_json_file(filename: str) -> dict:
    """加载JSON文件"""
    filepath = os.path.join(app.config['DATA_DIR'], filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"⚠️ 加载文件失败 {filename}: {e}")
        return {}

@app.route('/')
def index():
    """主页"""
    scenarios = load_json_file('scenarios.json')
    user_stats = progress_manager.get_user_stats()
    return render_template('index.html', 
                         scenarios=scenarios, 
                         user_stats=user_stats)

@app.route('/scenario/<scenario_id>')
def scenario(scenario_id):
    """场景页面"""
    scenarios = load_json_file('scenarios.json')
    challenges = load_json_file('challenges.json')
    
    scenario_data = scenarios.get(scenario_id)
    scenario_challenges = challenges.get(scenario_id, [])
    user_progress = progress_manager.get_scenario_progress(scenario_id)
    
    if not scenario_data:
        return "场景不存在", 404
    
    return render_template('scenario.html',
                         scenario=scenario_data,
                         challenges=scenario_challenges,
                         progress=user_progress)

@app.route('/challenge/<scenario_id>/<int:challenge_id>')
def challenge(scenario_id, challenge_id):
    """挑战页面"""
    scenarios = load_json_file('scenarios.json')
    challenges = load_json_file('challenges.json')
    
    scenario_data = scenarios.get(scenario_id)
    scenario_challenges = challenges.get(scenario_id, [])
    
    # 找到对应的挑战
    challenge_data = None
    for ch in scenario_challenges:
        if ch['id'] == challenge_id:
            challenge_data = ch
            break
    
    if not scenario_data or not challenge_data:
        return "挑战不存在", 404
    
    # 检查是否可以访问此挑战
    current_challenge = progress_manager.get_current_challenge(scenario_id)
    if challenge_id > current_challenge:
        return "请先完成前面的挑战", 403
    
    # 准备工作目录
    work_dir = os.path.join(app.config['USER_CODE_DIR'], scenario_id)
    os.makedirs(work_dir, exist_ok=True)
    
    # 复制必要的数据文件到工作目录
    sample_data_dir = os.path.join(app.config['ASSETS_DIR'], 'sample_data')
    for file in ['grades.txt', 'students_data.csv']:
        src = os.path.join(sample_data_dir, file)
        dst = os.path.join(work_dir, file)
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
    
    return render_template('challenge.html',
                         scenario=scenario_data,
                         challenge=challenge_data,
                         scenario_id=scenario_id)

@app.route('/api/execute', methods=['POST'])
def execute_code():
    """执行代码API"""
    data = request.get_json()
    
    code = data.get('code', '')
    scenario_id = data.get('scenario_id', '')
    challenge_id = data.get('challenge_id', 1)
    
    if not code.strip():
        return jsonify({
            'success': False,
            'error': '代码不能为空',
            'output': ''
        })
    
    # 准备工作目录
    work_dir = os.path.join(app.config['USER_CODE_DIR'], scenario_id)
    os.makedirs(work_dir, exist_ok=True)
    
    try:
        # 执行代码
        result = code_executor.execute_code(code, work_dir)
        
        # 保存代码到文件
        code_file = os.path.join(work_dir, f'challenge_{challenge_id}.py')
        with open(code_file, 'w', encoding='utf-8') as f:
            f.write(f"# 挑战 {challenge_id} 的解决方案\n")
            f.write(f"# 创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(code)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'系统错误: {str(e)}',
            'output': ''
        })

@app.route('/api/test', methods=['POST'])
def test_code():
    """测试代码API"""
    data = request.get_json()
    
    code = data.get('code', '')
    scenario_id = data.get('scenario_id', '')
    challenge_id = data.get('challenge_id', 1)
    
    if not code.strip():
        return jsonify({
            'passed': False,
            'message': '代码不能为空'
        })
    
    # 获取挑战数据
    challenges = load_json_file('challenges.json')
    scenario_challenges = challenges.get(scenario_id, [])
    
    challenge_data = None
    for ch in scenario_challenges:
        if ch['id'] == challenge_id:
            challenge_data = ch
            break
    
    if not challenge_data:
        return jsonify({
            'passed': False,
            'message': '挑战不存在'
        })
    
    # 准备工作目录
    work_dir = os.path.join(app.config['USER_CODE_DIR'], scenario_id)
    
    try:
        # 运行测试
        test_cases = challenge_data.get('test_cases', [])
        result = code_executor.test_code_against_challenges(code, test_cases, work_dir)
        
        # 如果测试通过，更新进度
        if result['passed']:
            points = challenge_data.get('points', 100)
            code_lines = len([line for line in code.split('\n') if line.strip() and not line.strip().startswith('#')])
            
            achievements = progress_manager.complete_challenge(
                scenario_id, challenge_id, points, code_lines
            )
            
            result['achievements'] = achievements
            result['points'] = points
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'passed': False,
            'message': f'测试执行错误: {str(e)}'
        })

@app.route('/api/hint/<scenario_id>/<int:challenge_id>/<int:level>')
def get_hint(scenario_id, challenge_id, level):
    """获取提示API"""
    challenges = load_json_file('challenges.json')
    scenario_challenges = challenges.get(scenario_id, [])
    
    challenge_data = None
    for ch in scenario_challenges:
        if ch['id'] == challenge_id:
            challenge_data = ch
            break
    
    if not challenge_data:
        return jsonify({'error': '挑战不存在'})
    
    hints = challenge_data.get('hints', [])
    
    # 找到对应级别的提示
    for hint in hints:
        if hint['level'] == level:
            return jsonify({'hint': hint['content']})
    
    return jsonify({'error': '提示不存在'})

@app.route('/api/progress')
def get_progress():
    """获取学习进度API"""
    return jsonify(progress_manager.get_user_stats())

@app.route('/api/progress/<scenario_id>')
def get_scenario_progress(scenario_id):
    """获取场景进度API"""
    progress = progress_manager.get_scenario_progress(scenario_id)
    return jsonify(progress)

@app.route('/api/reset/<scenario_id>', methods=['POST'])
def reset_progress(scenario_id):
    """重置场景进度API"""
    progress_manager.reset_scenario_progress(scenario_id)
    return jsonify({'success': True, 'message': '进度已重置'})

@app.route('/static/<path:filename>')
def static_files(filename):
    """静态文件服务"""
    return send_from_directory('static', filename)

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    print("🚀 启动Python学习冒险系统...")
    print(f"🌐 访问地址: http://{app.config['HOST']}:{app.config['PORT']}")
    print("📚 开始你的Python学习之旅吧！")
    
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )