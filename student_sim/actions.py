from enum import Enum

class StudentAction1(str, Enum):
    # Stage 0
    GUESS = "guess"
    CONFUSION = "confusion"
    WRONG_REASONING = "wrong_reasoning"
    AVOID = "avoid"
    OVERCONFIDENT = "overconfident"

    # Stage 1
    CLARIFICATION_REQUEST = "clarification_request"
    HESITATE = "hesitate"
    MIXED_REASONING = "mixed_reasoning"
    SELF_CORRECTION_ATTEMPT = "self_correction_attempt"

    # Stage 2
    EXPLAIN_BACK = "explain_back"
    PLAN_NEXT_STEP = "plan_next_step"
    DOUBLE_CHECK = "double_check"
    EXTENSION_QUESTION = "extension_question"

class StudentAction(str, Enum):
    # =========================
    # Stage 0: 基础编程失败（写不出来 / 跑不起来）
    # =========================

    SYNTAX_ERROR = "syntax_error"                 # 语法错误：缺冒号/括号/缩进/拼写
    COMPILE_ERROR = "compile_error"               # 编译错误（C/C++/Java）/静态检查失败
    RUNTIME_ERROR = "runtime_error"               # 运行时错误：NoneType、ZeroDivision、栈溢出等
    LOOP_CONSTRUCTION_FAIL = "loop_construction_fail"   # 不会写 for/while，循环变量不更新/死循环
    CONDITION_LOGIC_FAIL = "condition_logic_fail"       # if/else 结构写不对、条件表达式不成立
    INDEX_OUT_OF_BOUNDS = "index_out_of_bounds"         # 数组/字符串越界、i+1 越界、空数组未处理
    TYPE_MISMATCH = "type_mismatch"               # 类型不匹配：字符串当数字、list/dict 用错
    IO_PARSING_FAIL = "io_parsing_fail"           # 读入/输出格式错误：行数、分隔符、打印格式
    UNDEFINED_VARIABLE = "undefined_variable"     # 变量/函数未定义、作用域错误
    INCOMPLETE_SOLUTION = "incomplete_solution"   # 只写了框架/只处理特例/主逻辑缺失

    # =========================
    # Stage 1: 算法/逻辑失败（能运行但答案不对/超时）
    # =========================

    WRONG_ALGORITHM = "wrong_algorithm"           # 算法选择错误：该用 DP/贪心/双指针却用错
    LOGIC_BUG = "logic_bug"                       # 逻辑错误：判断条件、更新顺序、状态转移错误
    EDGE_CASE_MISSING = "edge_case_missing"       # 边界条件遗漏：n=0/1、全负数、重复值、极值
    OFF_BY_ONE = "off_by_one"                     # 边界偏差：< vs <=，range 上下界，索引偏一
    WRONG_INVARIANT = "wrong_invariant"           # 不变量/循环不变量错误：双指针移动条件错等
    WRONG_DATA_STRUCTURE = "wrong_data_structure" # 数据结构用错：该用哈希/堆/栈/并查集却不用或误用
    COMPLEXITY_TOO_HIGH = "complexity_too_high"   # 复杂度过高：TLE，暴力/重复计算
    DUPLICATE_COUNTING = "duplicate_counting"     # 重复计数/漏计：集合去重、计数逻辑问题
    FLOAT_PRECISION_ISSUE = "float_precision_issue" # 浮点精度/取整/比较误差
    MISINTERPRET_PROBLEM = "misinterpret_problem" # 题意误解（但代码结构完整）：子序列≠子串等

    # =========================
    # Stage 2: 解法正确但需要提升（自检/优化/泛化）
    # =========================

    VERIFY_WITH_CASES = "verify_with_cases"       # 主动用样例/自造边界测试验证
    COMPLEXITY_ANALYSIS = "complexity_analysis"   # 主动分析时间/空间复杂度
    REFACTOR_FOR_CLARITY = "refactor_for_clarity" # 重构：变量命名/拆函数/去补丁
    OPTIMIZE_SOLUTION = "optimize_solution"       # 优化：降复杂度/剪枝/记忆化/空间优化
    GENERALIZE_METHOD = "generalize_method"       # 泛化：条件变化、同类题、可扩展版本
    EXPLAIN_CORE_IDEA = "explain_core_idea"       # 能清楚解释核心思路/关键不变量/状态定义
