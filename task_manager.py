# 任务管理器 CLI —— 第一周实战项目
# 
# 这是一个命令行任务管理工具，你每天完成一个功能模块：
# 第1天：添加/列出/完成任务  →  用到基本函数 + 数据结构
# 第2天：给每个操作加上日志  →  用到装饰器
# 第3天：支持大任务列表分页  →  用到生成器
# 第4天：用文件保存任务      →  用到上下文管理器
# 第5天：过滤/排序/搜索任务  →  用到高阶函数
# 第6天：整合成完整工具
# 第7天：优化 + 加改进
# 
# ------------------------------------------------------------
# 从下面这个骨架开始，每天往里面填代码。
# 每个 "# TODO" 就是你要实现的功能。

import json
import time
import functools
from datetime import datetime

# ============================================================
# 第1天：核心数据结构 & 基本功能
# ============================================================

# 任务用字典表示，每个任务有以下字段：
#   id: 唯一编号
#   title: 任务标题
#   done: 是否完成 (True/False)
#   created_at: 创建时间

tasks = []  # 任务列表
next_id = 1

def log_action(func):
    """装饰器：记录每次操作的时间和方法名"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{now}] 执行了 {func.__name__}")
        result = func(*args, **kwargs)
        return result
    return wrapper

def timer(func):
    """装饰器：记录函数执行耗时"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  ⏱ 耗时: {elapsed:.4f}秒")
        return result
    return wrapper

@log_action
@timer
def add_task(title,deadline = None):
    """添加一个新任务"""
    global next_id
    task = {
        "id": next_id,
        "title": title,
        "done": False,
        "created_at": str(datetime.now()),
        "deadline":deadline
    }
    tasks.append(task)
    next_id += 1
    info = f'✅ 已添加任务：{title}'
    if deadline:
        info += f'截止：({deadline})'
    print(info)

@log_action
@timer
def list_tasks():
    if not tasks:
        print("📭 暂无任务")
        return
    for t in tasks:
        status = "✅" if t["done"] else "⏳"
        deadline = t.get("deadline", "无截止日期")
        if deadline and deadline != "无截止日期":
            dl_date = datetime.strptime(deadline, "%Y-%m-%d").date()
            today = datetime.now().date()
            if dl_date < today:
                mark = "🔴"
            elif dl_date == today:
                mark = "🟡"
            else:
                mark = "🟢"
        else:
            mark = "⚪"
            deadline = "无截止日期"
        print(f"  {t['id']}. {status} {mark} {t['title']}（{deadline}）")

@log_action
@timer
def mark_done(task_id):
    """将某个任务标记为已完成"""
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            print(f"✅ 任务 #{task_id} 已标记为完成")
            return
    print(f"❌ 找不到任务 #{task_id}")

@log_action
@timer
def delete_task(task_id):
    """删除某个任务"""
    global tasks
    before = len(tasks)
    tasks = [t for t in tasks if t["id"] != task_id]
    if len(tasks) < before:
        print(f"🗑️ 已删除任务 #{task_id}")
    else:
        print(f"❌ 找不到任务 #{task_id}")
# ============================================================
# 第2天：用装饰器给操作加日志
# ============================================================



# 第2天练习：把 log_action 和 timer 装饰器加到 add_task、list_tasks 等函数上

# ============================================================
# 第3天：用生成器实现分页
# ============================================================

def paginate(task_list, page_size=3):
    for i in range(0, len(task_list), page_size):
        yield task_list[i : i + page_size]
    """生成器：每次 yield 一页任务"""
    # TODO: 用 yield 每次返回 page_size 个任务
    # 例如有7个任务，page_size=3，就 yield 3次：[1,2,3] [4,5,6] [7]

def show_page(page_num, page_size=3):
    for page_no, page_tasks in enumerate(paginate(tasks, page_size), start=1):
        if page_no == page_num:
            for t in page_tasks:
                status = "✅" if t["done"] else "⏳"
                print(f"  {t['id']}. {status} {t['title']}")
            return
    print(f"📭 第 {page_num} 页不存在")
    """显示指定页的任务"""
    # TODO: 用 paginate 生成器获取第 page_num 页的任务并打印

# ============================================================
# 第4天：用上下文管理器保存/加载任务
# ============================================================

class TaskFileManager:
    """上下文管理器：把任务保存到 JSON 文件"""
    
    def __init__(self, filename="tasks.json"):
        self.filename = filename
    
    def __enter__(self):
        global tasks, next_id
        try:
            data = json.load(open(self.filename, "r", encoding="utf-8"))
            tasks = data.get("tasks", [])
            next_id = data.get("next_id", 1)
        except FileNotFoundError:
            tasks = []
            next_id = 1
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        data = {"tasks": tasks, "next_id": next_id}
        json.dump(data, open(self.filename, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        return False

        # TODO: 把当前 tasks 数据写入文件

# 第4天练习：用 with TaskFileManager() as f 来保存和加载任务

# ============================================================
# 第5天：用高阶函数过滤/排序/搜索
# ============================================================

def filter_tasks(predicate):
    return list(filter(predicate, tasks))
    """根据条件过滤任务"""
    # TODO: 用 filter() 筛选任务
    # 提示：filter(lambda t: t["done"], tasks) 可筛选已完成的任务

def sort_tasks(key_func, reverse=False):
    """根据指定规则排序"""
    return sorted(tasks, key=key_func, reverse=reverse)
    # TODO: 用 sorted() 和 key_func 对任务排序
    # 提示：sorted(tasks, key=lambda t: t["created_at"])

def search_tasks(keyword):
    return list(filter(lambda t: keyword in t["title"], tasks))
    """搜索标题包含关键字的任务"""
    # TODO: 用 filter() 和 lambda 实现

# ============================================================
# 第6-7天：整合成完整工具
# ============================================================

def main():
    with TaskFileManager("tasks.json"):
        """主程序循环"""
        print("=" * 40)
        print("  任务管理器 v1.0")
        print("=" * 40)
        print("命令: add / list / done / delete / page / search / quit")
        print("-" * 40)

        while True:
            cmd = input("> ").strip().lower()

            if cmd == "quit":
                print("👋 再见！")
                break
            elif cmd == "list":
                list_tasks()
            elif cmd.startswith("add "):
                parts = cmd.split()  # ["add", "交论文", "2026-07-25"]
                deadline = None
                # 如果最后一个部分看起来像日期，把它提取出来
                if len(parts) >= 3 and len(parts[-1]) == 10 and parts[-1][4] == "-" and parts[-1][7] == "-":
                    deadline = parts[-1]  # 最后一个是日期
                    title = " ".join(parts[1:-1])  # 中间的才是标题
                else:
                    title = cmd[4:]  # 没有日期，整个都是标题
                add_task(title, deadline)
            elif cmd.startswith("done "):
                mark_done(int(cmd[5:]))
            elif cmd.startswith("delete "):
                delete_task(int(cmd[7:]))
            elif cmd.startswith("page "):
                show_page(int(cmd[5:]))
            elif cmd.startswith("search "):
                results = search_tasks(cmd[7:])
                for t in results:
                    status = "✅" if t["done"] else "⏳"
                    print(f"  {t['id']}. {status} {t['title']}")
            else:
                print("未知命令，可用: add / list / done / delete / page / search / quit")

if __name__ == "__main__":
    main()
