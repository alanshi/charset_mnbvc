import os


def normalize_extensions(ext):
    """
    规范化文件扩展名参数。返回 None 表示匹配所有文件，否则返回小写扩展名元组（含前导点）。
    支持 None / "*" / ""（全部文件）、逗号分隔字符串（如 ".json,.jsonl"）或可迭代集合。
    """
    if ext is None:
        return None
    if isinstance(ext, str):
        raw = ext.strip()
        if not raw or raw in ("*", ".*"):
            return None
        parts = [p.strip() for p in raw.split(",") if p.strip()]
    else:
        parts = [str(p).strip() for p in ext if str(p).strip()]
    if not parts or any(p in ("*", ".*") for p in parts):
        return None
    normalized = []
    for p in parts:
        p_low = p.lower()
        normalized.append(p_low if p_low.startswith(".") else f".{p_low}")
    return tuple(normalized)


def get_file_paths(dir_path, suffix='.txt'):
    """
    获取文件夹下所有文件路径
    """
    exts = normalize_extensions(suffix)
    file_paths = []
    for root, dirs, files in os.walk(dir_path):
        for f in files:
            if exts is None or f.lower().endswith(exts):
                file_paths.append(os.path.join(root, f))
    return file_paths


def print_table(data: list):
    if not data:
        return

    headers = ["from", "to", "origin", "guess"]

    col_widths = [max(len(str(item[col])) for item in data) for col in headers]

    # 格式化字符串，设置每列的对齐方式
    left_aligned_format = " | ".join(
        "{{:<{}}}".format(width) for width in col_widths)

    print(left_aligned_format.format(*headers))
    print('-' * (sum(col_widths) + 3 * (len(col_widths) - 1)))

    # 打印数据行
    for item in data:
        print(left_aligned_format.format(
            item["from"], item["to"], item["origin"], item["guess"]))
