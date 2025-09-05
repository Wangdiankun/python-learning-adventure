"""
代码执行器 - 安全地执行用户Python代码
"""

import subprocess
import os
import sys
import time
import tempfile
import shutil
from typing import Dict, Any, Optional
import threading
import signal

class CodeExecutor:
    """安全的Python代码执行器"""
    
    def __init__(self, timeout: int = 10, max_memory: int = 100 * 1024 * 1024):
        self.timeout = timeout
        self.max_memory = max_memory
        self.dangerous_imports = {
            'os', 'sys', 'subprocess', 'shutil', 'importlib',
            'eval', 'exec', 'compile', '__import__'
        }
        self.dangerous_functions = {
            'open', 'input', 'raw_input'  # 暂时限制，后续按需开放
        }
    
    def is_safe_code(self, code: str) -> tuple[bool, str]:
        """
        检查代码安全性
        
        Returns:
            (is_safe, error_message)
        """
        lines = code.lower().split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # 检查危险导入
            if 'import' in line:
                for dangerous in self.dangerous_imports:
                    if dangerous in line:
                        return False, f"第{line_num}行: 不允许导入 {dangerous} 模块"
            
            # 检查危险函数调用
            for dangerous in self.dangerous_functions:
                if dangerous + '(' in line.replace(' ', ''):
                    # open函数特殊处理 - 只允许读取指定文件
                    if dangerous == 'open':
                        if self._is_safe_file_operation(line):
                            continue
                    return False, f"第{line_num}行: 不允许使用 {dangerous} 函数"
        
        return True, ""
    
    def _is_safe_file_operation(self, line: str) -> bool:
        """检查文件操作是否安全"""
        allowed_files = {
            'grades.txt', 'students_data.csv', 'report.txt',
            'analysis.txt', 'output.txt'
        }
        
        for filename in allowed_files:
            if filename in line:
                return True
        return False
    
    def execute_code(self, code: str, working_dir: str) -> Dict[str, Any]:
        """
        执行Python代码
        
        Args:
            code: 要执行的Python代码
            working_dir: 工作目录
            
        Returns:
            执行结果字典
        """
        # 安全检查
        is_safe, error_msg = self.is_safe_code(code)
        if not is_safe:
            return {
                'success': False,
                'error': f'安全检查失败: {error_msg}',
                'output': '',
                'execution_time': 0
            }
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp_file:
            # 添加必要的导入和设置
            full_code = self._prepare_code(code, working_dir)
            tmp_file.write(full_code)
            tmp_file_path = tmp_file.name
        
        try:
            start_time = time.time()
            
            # 执行代码
            result = subprocess.run(
                [sys.executable, tmp_file_path],
                cwd=working_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                env=self._get_safe_env()
            )
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            # 处理结果
            if result.returncode == 0:
                return {
                    'success': True,
                    'output': result.stdout,
                    'error': result.stderr if result.stderr else None,
                    'execution_time': execution_time
                }
            else:
                return {
                    'success': False,
                    'output': result.stdout,
                    'error': result.stderr or '代码执行失败',
                    'execution_time': execution_time
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': f'代码执行超时 (超过{self.timeout}秒)',
                'output': '',
                'execution_time': self.timeout
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'执行错误: {str(e)}',
                'output': '',
                'execution_time': 0
            }
        finally:
            # 清理临时文件
            try:
                os.unlink(tmp_file_path)
            except:
                pass
    
    def _prepare_code(self, user_code: str, working_dir: str) -> str:
        """准备要执行的代码"""
        # 添加工作目录切换
        prepared_code = f"""
import os
import sys

# 切换到工作目录
os.chdir(r'{working_dir}')

# 用户代码开始
{user_code}
"""
        return prepared_code
    
    def _get_safe_env(self) -> Dict[str, str]:
        """获取安全的执行环境"""
        # 复制当前环境但移除一些危险的环境变量
        safe_env = os.environ.copy()
        
        # 移除可能的危险环境变量
        dangerous_env_vars = ['PATH', 'PYTHONPATH']
        for var in dangerous_env_vars:
            if var in safe_env:
                # 保留基本的Python路径
                if var == 'PYTHONPATH':
                    safe_env[var] = os.path.dirname(sys.executable)
        
        return safe_env
    
    def test_code_against_challenges(self, code: str, test_cases: list, working_dir: str) -> Dict[str, Any]:
        """
        根据测试用例验证代码
        
        Args:
            code: 用户代码
            test_cases: 测试用例列表
            working_dir: 工作目录
            
        Returns:
            测试结果
        """
        # 先执行代码
        exec_result = self.execute_code(code, working_dir)
        
        if not exec_result['success']:
            return {
                'passed': False,
                'message': f"代码执行失败: {exec_result['error']}",
                'execution_result': exec_result
            }
        
        # 运行测试用例
        failed_tests = []
        passed_tests = []
        
        for i, test_case in enumerate(test_cases):
            try:
                if test_case.get('check_output'):
                    # 检查输出内容
                    output = exec_result['output']
                    expected = test_case.get('expected_contains', [])
                    
                    for expected_text in expected:
                        if expected_text not in output:
                            failed_tests.append(f"测试{i+1}: 输出中未找到 '{expected_text}'")
                            break
                    else:
                        passed_tests.append(f"测试{i+1}: 输出检查通过")
                
                elif test_case.get('check_file_exists'):
                    # 检查文件是否存在
                    filename = test_case['check_file_exists']
                    filepath = os.path.join(working_dir, filename)
                    
                    if not os.path.exists(filepath):
                        failed_tests.append(f"测试{i+1}: 文件 '{filename}' 不存在")
                    else:
                        passed_tests.append(f"测试{i+1}: 文件存在检查通过")
                
                elif test_case.get('check_file_content'):
                    # 检查文件内容
                    filename = test_case['check_file_content']
                    filepath = os.path.join(working_dir, filename)
                    expected = test_case.get('expected_contains', [])
                    
                    if os.path.exists(filepath):
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        for expected_text in expected:
                            if expected_text not in content:
                                failed_tests.append(f"测试{i+1}: 文件 '{filename}' 中未找到 '{expected_text}'")
                                break
                        else:
                            passed_tests.append(f"测试{i+1}: 文件内容检查通过")
                    else:
                        failed_tests.append(f"测试{i+1}: 文件 '{filename}' 不存在")
                        
            except Exception as e:
                failed_tests.append(f"测试{i+1}: 测试执行错误 - {str(e)}")
        
        # 返回测试结果
        all_passed = len(failed_tests) == 0
        
        if all_passed:
            message = f"🎉 所有测试通过! ({len(passed_tests)}/{len(test_cases)})"
        else:
            message = f"❌ {len(failed_tests)} 个测试失败:\n" + "\n".join(failed_tests)
        
        return {
            'passed': all_passed,
            'message': message,
            'passed_tests': len(passed_tests),
            'total_tests': len(test_cases),
            'execution_result': exec_result
        }