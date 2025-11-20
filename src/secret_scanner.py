"""敏感信息扫描模块 - 智能检测真实密钥"""

import re
from pathlib import Path
from typing import List, Dict


class SecretScanner:
    """扫描代码中的敏感信息（只检测真实的密钥值，不检测关键词）"""
    
    # 敏感信息的正则表达式模式（更严格，只匹配实际的密钥值）
    PATTERNS = {
        # AWS Access Key - 精确格式
        'AWS Access Key': r'AKIA[0-9A-Z]{16}',
        
        # GitHub Token - 精确格式
        'GitHub Token': r'gh[pousr]_[A-Za-z0-9]{36,}',
        
        # API Key - 必须有实际的值（至少30个字符的密钥）
        'API Key': r'(?i)(?:api[-_]?key|apikey)[\s]*[:=][\s]*["\']([a-zA-Z0-9_\-]{30,})["\']',
        
        # Secret - 必须有实际的值（至少30个字符）
        'Secret': r'(?i)(?:secret|secret[-_]?key)[\s]*[:=][\s]*["\']([a-zA-Z0-9_\-]{30,})["\']',
        
        # Password - 必须有实际的值（至少8个字符，且不是占位符）
        'Password': r'(?i)password[\s]*[:=][\s]*["\']([a-zA-Z0-9!@#$%^&*()_+\-=\[\]{};:,.<>?]{8,})["\']',
        
        # Private Key - SSH/TLS 私钥
        'Private Key': r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----',
        
        # Bearer Token - 只匹配实际的长token（至少40个字符）
        'Bearer Token': r'[bB]earer\s+([a-zA-Z0-9\-._~+/]{40,}=*)',
        
        # JWT Token - 完整的JWT格式
        'JWT Token': r'eyJ[A-Za-z0-9-_=]{20,}\.eyJ[A-Za-z0-9-_=]{20,}\.?[A-Za-z0-9-_.+/=]{20,}',
        
        # Database URL - 带有密码的连接字符串
        'Database URL': r'(?:mysql|postgresql|mongodb|redis)://[^:\s]+:[^@\s]{8,}@[^\s]+',
        
        # Slack Token
        'Slack Token': r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24,}',
        
        # Generic Token - 看起来像密钥的长字符串（至少40个字符）
        'Token': r'(?i)token[\s]*[:=][\s]*["\']([a-zA-Z0-9_\-]{40,})["\']',
    }
    
    # 忽略的文件和目录
    IGNORE_PATTERNS = {
        # 编译文件
        '*.pyc', '*.pyo', '*.so', '*.dll', '*.exe',
        # 依赖目录
        'node_modules', '.git', '__pycache__', 'venv', 'env', '.venv',
        # 示例文件
        '.env.example', '.env.template', 'env.example', 'example.env',
        # 构建文件
        '*.min.js', '*.bundle.js', 'dist', 'build',
        # 锁定文件
        'package-lock.json', 'yarn.lock', 'poetry.lock', 'Pipfile.lock',
        # 二进制文件
        '*.jpg', '*.png', '*.gif', '*.pdf', '*.zip', '*.tar', '*.gz',
        # 测试和文档
        'test_', 'tests', 'docs', 'README.md', 'CHANGELOG.md',
        # 扫描器自身
        'secret_scanner.py'
    }
    
    def __init__(self):
        self.compiled_patterns = {
            name: re.compile(pattern) 
            for name, pattern in self.PATTERNS.items()
        }
    
    def should_ignore(self, file_path: Path) -> bool:
        """检查文件是否应该被忽略"""
        file_str = str(file_path)
        file_name = file_path.name
        
        for pattern in self.IGNORE_PATTERNS:
            if pattern.startswith('*.'):
                # 文件扩展名匹配
                if file_path.suffix == pattern[1:]:
                    return True
            elif pattern.startswith('test_') or pattern == 'tests':
                # 测试文件
                if file_name.startswith('test_') or 'test' in file_path.parts:
                    return True
            elif pattern in file_str or pattern in file_name:
                return True
        
        return False
    
    def scan_file(self, file_path: Path) -> List[Dict]:
        """
        扫描单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            发现的敏感信息列表
        """
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    for secret_type, pattern in self.compiled_patterns.items():
                        matches = pattern.finditer(line)
                        for match in matches:
                            # 智能过滤误报
                            if self._is_false_positive(line, match.group(0), secret_type):
                                continue
                            
                            issues.append({
                                'file': str(file_path),
                                'line': line_num,
                                'type': secret_type,
                                'content': line.strip(),
                                'match': match.group(0)[:50] + '...' if len(match.group(0)) > 50 else match.group(0)
                            })
        except Exception:
            # 忽略无法读取的文件
            pass
        
        return issues
    
    def scan_directory(self, directory: Path) -> List[Dict]:
        """
        扫描整个目录
        
        Args:
            directory: 目录路径
            
        Returns:
            发现的所有敏感信息列表
        """
        all_issues = []
        
        for file_path in directory.rglob('*'):
            if file_path.is_file() and not self.should_ignore(file_path):
                issues = self.scan_file(file_path)
                all_issues.extend(issues)
        
        return all_issues
    
    def _is_false_positive(self, line: str, match: str, secret_type: str) -> bool:
        """智能判断是否为误报"""
        line_lower = line.lower()
        match_lower = match.lower()
        
        # 1. 检查是否在注释中（且不是实际的密钥）
        comment_markers = ['#', '//', '/*', '*/', '<!--', '-->']
        if any(marker in line for marker in comment_markers):
            # 如果注释中包含示例、说明等关键词，很可能是文档
            doc_keywords = ['example', 'sample', 'demo', '示例', '例如', 'e.g.', 'for example']
            if any(kw in line_lower for kw in doc_keywords):
                return True
            
            # 如果只是提到关键词，不是实际的值
            descriptive_phrases = [
                'your ', 'the ', 'a ', 'an ',
                'bearer token', 'api key', 'secret key',
                'access token', 'auth token'
            ]
            if any(phrase in match_lower for phrase in descriptive_phrases):
                return True
        
        # 2. 检查是否是占位符
        placeholders = [
            'your_', 'my_', 'user_', 'insert_', 'add_', 'put_',
            'replace', 'change', 'update', 'set_', 'enter_',
            'xxx', '***', '...', '000', '111', '123',
            'test', 'example', 'sample', 'demo', 'fake',
            'placeholder', 'dummy'
        ]
        if any(ph in match_lower for ph in placeholders):
            return True
        
        # 3. 检查是否是空值或默认值
        empty_values = [
            '= ""', "= ''", '= ``', '= null', '= none', '= undefined',
            '=""', "=''", '=null', '=none',
            ': ""', ": ''", ': null', ': none',
            '""', "''", 'null', 'none'
        ]
        if any(val in line_lower for val in empty_values):
            return True
        
        # 4. 检查是否是环境变量引用（不是实际的值）
        env_patterns = [
            'process.env.', 'os.environ', 'os.getenv', 'env.get',
            '$env:', '${', '%', 'ENV[', 'getenv'
        ]
        if any(pat in line for pat in env_patterns):
            return True
        
        # 5. 检查是否只是关键词定义（不是值）
        keyword_only_patterns = [
            'bearer token', 'api key', 'api_key', 'secret key',
            'password', 'token', 'authorization',
            # 只要关键词，不要实际值
            r'bearer\s+token',
            r'api\s+key',
            r'secret\s+key'
        ]
        # 如果匹配的内容本身就只是这些关键词（不到20个字符）
        if len(match) < 20:
            for pattern in keyword_only_patterns:
                if re.search(pattern, match_lower):
                    return True
        
        # 6. 检查是否在文档或README中
        if 'readme' in line_lower or 'documentation' in line_lower:
            return True
        
        # 7. 特殊检查：Bearer Token
        if secret_type == 'Bearer Token':
            # 如果只是 "Bearer Token" 这个词，不是实际的token
            if match.lower() == 'bearer token' or 'bearer token:' in line_lower:
                return True
            # 如果token太短（少于30个字符），可能不是真实token
            token_part = match.split()[-1] if ' ' in match else match
            if len(token_part) < 30:
                return True
        
        # 8. 特殊检查：Password
        if secret_type == 'Password':
            # 常见的测试密码
            test_passwords = ['password', '12345678', 'test1234', 'admin123']
            if any(tp in match_lower for tp in test_passwords):
                return True
        
        return False
    
    def generate_gitignore_secrets(self, issues: List[Dict]) -> str:
        """
        基于发现的问题生成 .gitignore 建议
        
        Args:
            issues: 敏感信息列表
            
        Returns:
            .gitignore 内容建议
        """
        files = set(issue['file'] for issue in issues)
        
        lines = ["# 敏感信息文件 (由 RepoFlow 生成)"]
        for file in sorted(files):
            lines.append(Path(file).name)
        
        return '\n'.join(lines)
