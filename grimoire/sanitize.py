"""クエリパラメータ検証・XMLサニタイズ・エラーSVG生成・SVG構造検証ユーティリティ / Query validation, XML sanitization, error SVG rendering, and SVG validation utilities."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from grimoire.theme import (
    build_common_defs,
    build_manuscript_frame,
    get_theme,
    normalize_theme,
)

# GitHub ユーザー名の公式制約（1〜39文字、英数字と単一ハイフン、連続ハイフン禁止、先頭末尾は英数字） / GitHub username rules (1 to 39 chars, alphanumeric and single hyphens, no consecutive/edge hyphens)
GITHUB_USERNAME_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9]|-(?=[a-zA-Z0-9])){0,38}$")
_CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
_MULTI_SPACE_RE = re.compile(r"\s+")


def validate_username(raw: str | None) -> str:
    """GitHub ユーザー名を検証して正規化済み文字列を返す。不正時は ValueError を送出する / Validate and normalize a GitHub username; raise ValueError if invalid."""
    if raw is None:
        raise ValueError("Missing required parameter: username")
    candidate = raw.strip()
    if not candidate:
        raise ValueError("Parameter 'username' cannot be empty")
    if not GITHUB_USERNAME_RE.match(candidate):
        raise ValueError("Invalid GitHub username format")
    return candidate


def clean_text(raw: str | None, default: str = "", max_len: int = 80) -> str:
    """制御文字・連続空白を除去し、最大文字数以内へ安全に整形する（生の文字を返し描画時にescapeする） / Strip control chars, collapse spaces, and truncate to max_len (raw text escaped at render time)."""
    if raw is None:
        return default
    cleaned = _CONTROL_CHARS_RE.sub("", raw)
    cleaned = _MULTI_SPACE_RE.sub(" ", cleaned).strip()
    if not cleaned:
        return default
    if max_len > 0 and len(cleaned) > max_len:
        if max_len <= 1:
            return cleaned[:max_len]
        return cleaned[: max_len - 1] + "…"
    return cleaned


def parse_int_param(raw: str | None, default: int, min_val: int, max_val: int) -> int:
    """整数クエリをパースし、[min_val, max_val] の範囲へクランプする / Parse an integer query parameter and clamp it to [min_val, max_val]."""
    if raw is None or not raw.strip():
        return default
    try:
        val = int(raw.strip())
    except ValueError:
        return default
    return max(min_val, min(max_val, val))


def parse_float_param(raw: str | None, default: float, min_val: float, max_val: float) -> float:
    """浮動小数点クエリをパースし、有限値かつ [min_val, max_val] の範囲へクランプする / Parse a finite float query parameter and clamp it to [min_val, max_val]."""
    if raw is None or not raw.strip():
        return default
    try:
        val = float(raw.strip())
    except ValueError:
        return default
    if not (-1e9 < val < 1e9):
        return default
    return max(min_val, min(max_val, val))


def parse_bool_param(raw: str | None, default: bool = False) -> bool:
    """真偽値クエリ（true/1/yes/on 等）を bool に変換する / Parse a boolean query parameter (true/1/yes/on, etc.) into bool."""
    if raw is None or not raw.strip():
        return default
    norm = raw.strip().lower()
    if norm in {"1", "true", "yes", "on"}:
        return True
    if norm in {"0", "false", "no", "off"}:
        return False
    return default


def parse_items(
    raw_list: list[str],
    max_items: int = 8,
    max_left: int = 32,
    max_right: int = 64,
) -> list[tuple[str, str]]:
    """繰り返し指定された item=Left|Right（または Left::Right）を安全にパースする / Safely parse repeated item=Left|Right (or Left::Right) query parameters."""
    parsed: list[tuple[str, str]] = []
    for raw in raw_list:
        if len(parsed) >= max_items:
            break
        cleaned_raw = _CONTROL_CHARS_RE.sub("", raw).strip()
        if not cleaned_raw:
            continue
        if "|" in cleaned_raw:
            left_raw, right_raw = cleaned_raw.split("|", 1)
        elif "::" in cleaned_raw:
            left_raw, right_raw = cleaned_raw.split("::", 1)
        else:
            left_raw, right_raw = cleaned_raw, ""
        left = clean_text(left_raw, default="", max_len=max_left)
        right = clean_text(right_raw, default="", max_len=max_right)
        if not left and not right:
            continue
        parsed.append((left or "-", right))
    return parsed


def parse_glow_indices(raw: str | None, count: int, default_indices: set[int]) -> set[int]:
    """発光対象行インデックス指定（all / none / 0,1,3）を解釈して集合で返す / Parse glow row selection (all, none, or 0-based indices like 0,1,3) into a set."""
    if count <= 0:
        return set()
    if raw is None or not raw.strip():
        return {i for i in default_indices if 0 <= i < count}
    norm = raw.strip().lower()
    if norm == "all":
        return set(range(count))
    if norm == "none":
        return set()
    indices: set[int] = set()
    for token in norm.split(","):
        token = token.strip()
        if not token:
            continue
        try:
            idx = int(token)
        except ValueError:
            continue
        if 0 <= idx < count:
            indices.add(idx)
    return indices


def validate_svg(svg_text: str) -> None:
    """生成済み SVG に <rect> 要素が含まれないこと、かつ XML として妥当であることを検証する / Verify generated SVG has no <rect> elements and parses cleanly as valid XML."""
    stripped = re.sub(r"<!--[\s\S]*?-->", "", svg_text)
    if re.search(r"<rect\b", stripped):
        raise ValueError("Generated SVG must remain transparent without <rect> elements.")
    ET.fromstring(svg_text)


def _wrap_message(message: str, max_chars: int = 56) -> tuple[str, str]:
    """エラーメッセージを最大2行に分割する / Split an error message into at most two display lines."""
    clean_msg = clean_text(message, default="An unexpected arcane disturbance occurred.", max_len=max_chars * 2)
    if len(clean_msg) <= max_chars:
        return clean_msg, ""
    split_pos = clean_msg.rfind(" ", 0, max_chars)
    if split_pos < 12:
        split_pos = max_chars
    line1 = clean_msg[:split_pos].strip()
    line2 = clean_text(clean_msg[split_pos:].strip(), default="", max_len=max_chars)
    return line1, line2


def build_error_svg(
    title: str,
    message: str,
    theme_key: str = "dark",
    width: int = 470,
    height: int = 136,
) -> str:
    """README上で画像破損を起こさないための魔導書風エラー通知SVGを生成する（<rect>不使用） / Build a grimoire-styled transparent error notice SVG (no <rect>) to avoid broken README images."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "err")

    safe_title = escape(clean_text(title, default="Arcana Interrupted", max_len=42))
    line1, line2 = _wrap_message(message, max_chars=54)
    esc_l1 = escape(line1)
    esc_l2 = escape(line2)

    line2_el = (
        f'\n  <text x="24" y="102" class="font-scribe-body" font-size="15.5" fill="var(--ink-dim, {theme.ink_dim})">{esc_l2}</text>'
        if esc_l2
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}
  </defs>

{frame_body}

  <!-- 警告印章とエラー内容 / Warning sigil and error details -->
  <polygon points="0,-6 6,0 0,6 -6,0" transform="translate(30, 38)" fill="none" stroke="var(--rubric, {theme.rubric})" stroke-width="1.2"/>
  <circle cx="30" cy="38" r="1.6" fill="var(--rubric-glow, {theme.rubric_glow})"/>
  <text x="44" y="44" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--rubric, {theme.rubric})">{safe_title}</text>
  <line x1="22" y1="54" x2="{width - 22}" y2="54" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="2,3" stroke-opacity="0.55"/>
  <text x="24" y="79" class="font-scribe-body" font-size="16" fill="var(--ink, {theme.ink})">{esc_l1}</text>{line2_el}
</svg>
"""
