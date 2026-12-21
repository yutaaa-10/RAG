from .models import Document, Chunk
import re
from bisect import bisect_left
import ast


def py_chunking(document: Document, max_chars: int = 2000) -> list[Chunk]:
    if not 1 <= max_chars <= 2000:
        raise ValueError("max_chars must be between 1 and 2000")

    content = document.content
    line_starts = [0]
    for line in content.splitlines(keepends=True):
        line_starts.append(line_starts[-1] + len(line))

    statement_ranges: list[tuple[int, int]] = []
    try:
        tree = ast.parse(content)
    except SyntaxError:
        pass
    else:
        # ファイル内のコードを意味のアル分のまとまりにして,statement_rangesに入れる
        for node in ast.walk(tree):
            if not isinstance(node, ast.stmt) or node.end_lineno is None:
                continue

            first_line = node.lineno
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            ):
                if node.decorator_list:
                    first_line = node.decorator_list[0].lineno

            start_pos = line_starts[first_line - 1]
            end_pos = line_starts[node.end_lineno]
            statement_ranges.append((start_pos, end_pos))

    statement_ranges.sort()

    # 各文が元のファイルで占める範囲を、開始位置と終了位置のペアで記録する
    chunks: list[Chunk] = []
    start = 0

    while start < len(content):
        # 上限位置を決める
        end = min(start + max_chars, len(content))
        # まだ文章が残っているなら
        if end < len(content):
            newline = content.rfind("\n", start, end)
            if newline != -1:
                cut = newline + 1
            else:
                cut = end
            # この時点でcutは改行がある場合は最後の改行、なければ、その上限の文字つまりend

            # statement_rangesに入っている切れ目のどこかを調べてる
            # どちらの if にも入らないときは,「今見ている文では cut を変えず、次の文を調べる」
            for stmt_start, stmt_end in statement_ranges:
                if stmt_start >= end:
                    break
                if start < stmt_start < end < stmt_end:
                    cut = stmt_start
                    break

            end = cut

        chunks.append(Chunk(
            chunk_id=len(chunks),
            file_path=document.file_path,
            file_type=document.file_type,
            content=content[start:end],
            first_character_index=start,
            last_character_index=end - 1,
        ))
        start = end

    return chunks


def md_chunking(document: Document, max_chars: int = 2000) -> list[Chunk]:
    if not 1 <= max_chars <= 2000:
        raise ValueError("max_chars must be positive")

    content = document.content
    heading_positions: list[int] = []
    offset = 0
    fence = ""

    for line in content.splitlines(keepends=True):
        line_text = line.rstrip("\r\n")
        # コードブロックの開始・終了の候補を探す（'か~が3個以上）
        fence_match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line_text)

        if fence_match:
            marker, rest = fence_match.groups()
            if not fence:
                fence = marker
            elif marker.startswith(fence) and not rest.strip():
                fence = ""
        # コードブロックの外にある見出し（# が1〜6個）の開始位置を記録する
        elif not fence and re.match(r"^ {0,3}#{1,6}(?:[ \t]|$)", line_text):
            heading_positions.append(offset)
        offset += len(line)

    chunks: list[Chunk] = []
    start = 0

    while start < len(content):
        end = min(start + max_chars, len(content))

        if end < len(content):
            index = bisect_left(heading_positions, end + 1) - 1
            if index >= 0 and heading_positions[index] > start:
                end = heading_positions[index]
            else:
                search_start = start
                if index >= 0 and heading_positions[index] == start:
                    heading_end = content.find("\n", start, end)
                    search_start = (
                        heading_end + 1 if heading_end != -1 else end
                    )
                    while (
                        search_start < end and content[search_start].isspace()
                    ):
                        search_start += 1

                paragraph = content.rfind("\n\n", search_start, end)
                newline = content.rfind("\n", search_start, end)
                sentence = content.rfind("。", search_start, end)

                if paragraph != -1:
                    end = paragraph + 2
                elif newline != -1:
                    end = newline + 1
                elif sentence != -1:
                    end = sentence + 1

        chunks.append(Chunk(
            chunk_id=len(chunks),
            file_path=document.file_path,
            file_type=document.file_type,
            content=content[start:end],
            first_character_index=start,
            last_character_index=end - 1,
        ))
        start = end

    return chunks


def txt_chunking(document: Document, max_chars: int = 2000) -> list[Chunk]:
    if not 1 <= max_chars <= 2000:
        raise ValueError("max_chars must be positive")

    content = document.content
    chunks: list[Chunk] = []
    start = 0

    while start < len(content):
        end = min(start + max_chars, len(content))

        if end < len(content):
            paragraph = content.rfind("\n\n", start, end)
            newline = content.rfind("\n", start, end)
            sentence = content.rfind("。", start, end)

            if paragraph != -1:
                end = paragraph + 2
            elif newline != -1:
                end = newline + 1
            elif sentence != -1:
                end = sentence + 1

        chunk = Chunk(
            chunk_id=len(chunks),
            file_path=document.file_path,
            file_type=document.file_type,
            content=content[start:end],
            first_character_index=start,
            last_character_index=end - 1,
        )
        chunks.append(chunk)
        start = end

    return chunks


def chunking(documents: list[Document], max_chars: int = 2000) -> list[Chunk]:
    """Split documents into chunks of at most max_chars characters."""
    chunks: list[Chunk] = []

    for document in documents:
        if document.file_type == ".py":
            file_chunks = py_chunking(document, max_chars=max_chars)
        elif document.file_type == ".md":
            file_chunks = md_chunking(document, max_chars=max_chars)
        elif document.file_type == ".txt":
            file_chunks = txt_chunking(document, max_chars=max_chars)
        else:
            continue

        for chunk in file_chunks:
            chunks.append(chunk)

    return chunks
