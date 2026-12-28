#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""coherence_check.py 测试套件 — 10+ 测试用例

覆盖：TOC 锚点归一化、假阳性修复验证、边界场景
来源：Phase 2.0.2 — TOC 锚点假阳性修复
"""
import sys
import unittest
sys.path.insert(0, '.')
from coherence_check import _normalize_anchor


class TestNormalizeAnchor(unittest.TestCase):
    """_normalize_anchor() 假阳性修复验证"""

    def test_01_basic_ascii_heading(self):
        """1. 基础 ASCII 标题"""
        self.assertEqual(
            _normalize_anchor("hello-world"),
            "hello-world"
        )

    def test_02_chinese_with_english(self):
        """2. 中文+英文混排"""
        self.assertEqual(
            _normalize_anchor("产品Product-A系列"),
            _normalize_anchor("产品product-a系列")
        )

    def test_03_fullwidth_alphanum(self):
        """3. 全角字母数字 → 半角"""
        self.assertEqual(
            _normalize_anchor("产品ＡＢＣ-１２３"),
            _normalize_anchor("产品abc-123")
        )

    def test_04_url_encoded_chinese(self):
        """4. URL 编码的中文锚点"""
        import urllib.parse
        encoded = urllib.parse.quote("产品与服务")
        self.assertEqual(
            _normalize_anchor(encoded),
            _normalize_anchor("产品与服务")
        )

    def test_05_zero_width_characters(self):
        """5. 零宽字符被剥离"""
        text_with_zw = "Hello\u200bWorld\u200cTest\u200dData"
        text_clean = "HelloWorldTestData"
        self.assertEqual(
            _normalize_anchor(text_with_zw),
            _normalize_anchor(text_clean)
        )

    def test_06_non_breaking_space(self):
        """6. 非断空格 (U+00A0) 等同于普通空格"""
        self.assertEqual(
            _normalize_anchor("Section\u00a0One"),
            _normalize_anchor("Section One")
        )

    def test_07_chinese_punctuation_comprehensive(self):
        """7. 中文标点全覆盖"""
        # 顿号、书名号、方头括号、省略号
        self.assertEqual(
            _normalize_anchor("产品、服务、与维护"),
            _normalize_anchor("产品,服务,与维护")
        )
        self.assertEqual(
            _normalize_anchor("《研究报告》摘要"),
            _normalize_anchor("研究报告摘要")
        )
        self.assertEqual(
            _normalize_anchor("【重要】更新说明"),
            _normalize_anchor("重要更新说明")
        )

    def test_08_unicode_dash_variants(self):
        """8. Unicode 连字符变体统一"""
        variants = [
            "part\u2010one",  # hyphen
            "part\u2011one",  # non-breaking hyphen
            "part\u2012one",  # figure dash
            "part\u2013one",  # en dash
            "part\u2014one",  # em dash
            "part\u2212one",  # minus sign
        ]
        expected = "part-one"
        for v in variants:
            with self.subTest(variant=hex(ord(v[4]))):
                self.assertEqual(_normalize_anchor(v), expected)

    def test_09_fullwidth_space(self):
        """9. 全角空格 (U+3000) 等同于半角空格"""
        self.assertEqual(
            _normalize_anchor("Section\u3000Two"),
            _normalize_anchor("Section Two")
        )

    def test_10_middle_dot_removal(self):
        """10. 中间点等特殊符号被移除"""
        self.assertEqual(
            _normalize_anchor("产品·服务·解决方案"),
            _normalize_anchor("产品服务解决方案")
        )

    def test_11_bom_prefix(self):
        """11. BOM (U+FEFF) 前缀被剥离"""
        self.assertEqual(
            _normalize_anchor("\ufeffIntroduction"),
            _normalize_anchor("Introduction")
        )

    def test_12_mixed_quote_marks(self):
        """12. 中英文引号混用统一"""
        self.assertEqual(
            _normalize_anchor('"Hello World"'),
            _normalize_anchor('\u201cHello World\u201d')
        )

    def test_13_markdown_heading_with_trailing_chars(self):
        """13. Markdown 标题含尾随字符"""
        # 标题 "## 产品·服务" → TOC 链接 [产品·服务](#产品服务)
        heading_normalized = _normalize_anchor("产品·服务")
        toc_normalized = _normalize_anchor("产品服务")
        # Anchor 中的 · 被 strip，因此归一化后应一致
        self.assertEqual(
            _normalize_anchor("产品服务"),
            _normalize_anchor("产品·服务")
        )

    def test_14_nfkc_vs_nfc(self):
        """14. NFKC 归一化：全角罗马数字 → 半角"""
        # 全角 Ⅳ (U+2163) → NFKC 应转 iv
        self.assertEqual(
            _normalize_anchor("Phase\u2163"),
            _normalize_anchor("Phaseiv")
        )

    def test_15_multiple_consecutive_dashes(self):
        """15. 多个连续连字符压缩为单个"""
        self.assertEqual(
            _normalize_anchor("A---B---C"),
            "a-b-c"
        )

    def test_16_leading_trailing_dashes(self):
        """16. 首尾连字符被剥离"""
        self.assertEqual(
            _normalize_anchor("---hello-world---"),
            "hello-world"
        )


class TestTOCDetection(unittest.TestCase):
    """TOC 锚点提取与匹配集成测试"""

    def test_full_document_toc_mapping(self):
        """集成测试：完整文档的 TOC-正文标题匹配"""
        from coherence_check import _extract_headings, _extract_toc_anchors

        md_content = """# 主标题

## 执行摘要

## 第1章 市场分析

### 1.1 行业趋势（2024-2026）

### 1.2 竞争格局·五大厂商

## 第2章 产品与服务

### 2.1 A/B 测试框架

### 2.2 【重点】核心优势

## 第3章 《研究报告》结论

- [执行摘要](#执行摘要)
- [第1章 市场分析](#第1章-市场分析)
  - [1.1 行业趋势（2024-2026）](#11-行业趋势2024-2026)
  - [1.2 竞争格局·五大厂商](#12-竞争格局五大厂商)
- [第2章 产品与服务](#第2章-产品与服务)
  - [2.1 A/B 测试框架](#21-ab-测试框架)
  - [2.2 【重点】核心优势](#22-重点核心优势)
- [第3章 《研究报告》结论](#第3章-研究报告结论)
"""

        headings = _extract_headings(md_content)
        toc_anchors = _extract_toc_anchors(md_content)

        missing = headings - toc_anchors
        extra = toc_anchors - headings

        self.assertEqual(
            len(missing), 0,
            f"正文标题无TOC匹配: {sorted(missing) if missing else '无'}"
        )
        self.assertEqual(
            len(extra), 0,
            f"TOC无正文标题: {sorted(extra) if extra else '无'}"
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)