import json
import os
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import yaml

from tests import ROOT


TEMPLATE = ROOT / "_includes" / "components" / "grx_site_nav.html"
BASEURL = "/fourier-grx-M4"
LIQUID_GEM_HOME_CANDIDATES = (os.environ.get("LIQUID_GEM_HOME"),)

HARDWARE_CHILDREN_ZH = [
    "机型与设备参数",
    "执行器与传动",
    "训练任务的机型参数差异",
    "电气与安全链路",
    "IO Board",
]
HARDWARE_CHILDREN_EN = [
    "Models and Device Parameters",
    "Actuators and Transmission",
    "Training Parameter Differences by Model",
    "Electrical and Safety Chain",
    "IO Board",
]
ACTUATOR_CHILDREN_ZH = [
    "类型与型号",
    "传动与换算",
    "协议与速度前馈",
    "版本记录",
]
ACTUATOR_CHILDREN_EN = [
    "Types and Models",
    "Transmission and Conversions",
    "Protocol and Velocity Feedforward",
    "Version Records",
]
RELEASE_CHILDREN_ZH = [
    "Fourier-GRX 固件",
    "Fourier-M4 固件",
    "IO Board 固件",
    "执行器固件",
]
RELEASE_CHILDREN_EN = [
    "Fourier-GRX Firmware",
    "Fourier-M4 Firmware",
    "IO Board Firmware",
    "Actuator Firmware",
]
IOBOARD_CHILDREN_ZH = [
    "硬件与接口",
    "通信与 UDP 接口",
    "Python 上位机接口",
    "电量显示与 LED",
    "OTA 升级",
    "固件版本说明",
    "常见问题",
]
IOBOARD_CHILDREN_EN = [
    "Hardware and Interfaces",
    "Communication and UDP API",
    "Python Host API",
    "Battery Display and LEDs",
    "OTA Update",
    "Firmware Changelog",
    "Troubleshooting",
]

RUBY_RENDERER = r'''
require "liquid"
require "json"

module NavExpr
  def self.resolve(token, context)
    token = token.strip
    return nil if token == "nil"
    return true if token == "true"
    return false if token == "false"
    if (token.start_with?('"') && token.end_with?('"')) ||
       (token.start_with?("'") && token.end_with?("'"))
      return token[1...-1]
    end
    if token.match?(/\A-?\d+(?:\.\d+)?\z/)
      return token.include?(".") ? token.to_f : token.to_i
    end
    parts = token.split(".")
    value = context[parts.shift]
    parts.each do |part|
      value = value[part] if value.respond_to?(:[])
    end
    value
  end

  def self.evaluate(expression, context)
    match = expression.strip.match(/\A(.+?)\s+(contains|==|!=|>=|<=|>|<)\s+(.+)\z/)
    return !!resolve(expression, context) unless match
    left = resolve(match[1], context)
    right = resolve(match[3], context)
    case match[2]
    when "contains" then left.respond_to?(:include?) && left.include?(right)
    when "==" then left == right
    when "!=" then left != right
    when ">=" then left.to_f >= right.to_f
    when "<=" then left.to_f <= right.to_f
    when ">" then left.to_f > right.to_f
    when "<" then left.to_f < right.to_f
    else false
    end
  end
end

module NavFilters
  def where_exp(input, variable, expression)
    return input unless input.respond_to?(:select)
    input = input.values if input.is_a?(Hash)
    input.select do |object|
      @context.stack do
        @context[variable] = object
        NavExpr.evaluate(expression, @context)
      end
    end
  end

  def where(input, property, value)
    return input unless input.respond_to?(:select)
    input = input.values if input.is_a?(Hash)
    input.select do |object|
      object.respond_to?(:[]) && object[property] == value
    end
  end

  def relative_url(input)
    return input if input.nil?
    input = input.to_s
    return input if input.start_with?("http://", "https://", "//")
    base = @context.registers[:baseurl].to_s
    return input if base.empty? || input == base || input.start_with?(base + "/")
    base + input
  end
end

Liquid::Template.register_filter(NavFilters)

class NavIncludeTag < Liquid::Tag
  def initialize(tag_name, markup, tokens)
    super
    @markup = markup.strip
  end

  def render(_context)
    ""
  end
end
Liquid::Template.register_tag("include", NavIncludeTag)

payload = JSON.parse(STDIN.read)
template = Liquid::Template.parse(File.read(ARGV[0], encoding: "UTF-8"))
puts template.render(
  { "site" => payload["site"], "page" => payload["page"] },
  { :registers => { :baseurl => payload["baseurl"] } }
)
'''


class _Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []
        self.text_parts = []

    def text(self):
        return "".join(self.text_parts) + "".join(
            child.text() for child in self.children if isinstance(child, _Node)
        )


class _NavParser(HTMLParser):
    _VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in self._VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(_Node(tag, attrs, self.stack[-1]))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].text_parts.append(data)


def parse_html(text):
    parser = _NavParser()
    parser.feed(text)
    return parser.root


def has_class(node, name):
    return name in (node.attrs.get("class") or "").split()


def direct_children(node, tag, class_name=None):
    return [
        child
        for child in node.children
        if isinstance(child, _Node)
        and child.tag == tag
        and (class_name is None or has_class(child, class_name))
    ]


def find_first(node, tag, class_name=None, node_id=None):
    for child in node.children:
        if not isinstance(child, _Node):
            continue
        if child.tag == tag:
            class_ok = class_name is None or has_class(child, class_name)
            id_ok = node_id is None or child.attrs.get("id") == node_id
            if class_ok and id_ok:
                return child
        found = find_first(child, tag, class_name, node_id)
        if found is not None:
            return found
    return None


def find_all(node, tag, class_name=None):
    result = []
    for child in node.children:
        if not isinstance(child, _Node):
            continue
        if child.tag == tag and (class_name is None or has_class(child, class_name)):
            result.append(child)
        result.extend(find_all(child, tag, class_name))
    return result


def link_of(item):
    links = direct_children(item, "a", "nav-list-link")
    return links[0] if links else None


def button_of(item):
    buttons = direct_children(item, "button", "nav-list-expander")
    return buttons[0] if buttons else None


def nested_list_of(item):
    lists = direct_children(item, "ul", "nav-list")
    return lists[0] if lists else None


def item_children(item):
    nested = nested_list_of(item)
    return direct_children(nested, "li", "nav-list-item") if nested is not None else []


def item_titles(item):
    return [link_of(child).text().strip() for child in item_children(item)]


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise AssertionError(f"{path}: missing front matter")
    end = text.find("\n---", 4)
    if end == -1:
        raise AssertionError(f"{path}: unterminated front matter")
    data = yaml.safe_load(text[4:end])
    if not isinstance(data, dict):
        raise AssertionError(f"{path}: front matter is not a mapping")
    return data


def page_url(path):
    relative = path.relative_to(ROOT)
    if relative.name == "index.md":
        folder = relative.parent
        return "/" if str(folder) == "." else f"/{folder.as_posix()}/"
    return "/" + relative.with_suffix(".html").as_posix()


def load_pages():
    pages = []
    sources = [ROOT / "index.md", *sorted((ROOT / "docs").rglob("*.md"))]
    for path in sources:
        if not path.is_file():
            continue
        data = front_matter(path)
        if "title" not in data:
            continue
        pages.append(
            {
                "title": str(data["title"]),
                "parent": data.get("parent"),
                "nav_order": data.get("nav_order"),
                "nav_exclude": data.get("nav_exclude"),
                "url": page_url(path),
                "lang": data.get("lang"),
            }
        )
    return pages


def find_liquid_env(ruby):
    for gem_home in (None, *LIQUID_GEM_HOME_CANDIDATES):
        if gem_home is not None and not Path(gem_home).is_dir():
            continue
        env = os.environ.copy()
        if gem_home is not None:
            env["GEM_HOME"] = gem_home
            env["GEM_PATH"] = gem_home
        probe = subprocess.run(
            [ruby, "-e", "require 'liquid'"],
            capture_output=True,
            text=True,
            env=env,
            timeout=20,
        )
        if probe.returncode == 0:
            return env
    return None


class SiteNavLiquidRenderTest(unittest.TestCase):
    """Render the real nav include with Liquid and test Jekyll-shaped page data.

    This is a Liquid 4 render with minimal Jekyll-compatible `where_exp`,
    `where`, `relative_url`, and `include` shims. It is not a full Jekyll build;
    includes for task/reference groups are intentionally stubbed because the
    sidebar logic under test is the generic tree branch. When Ruby Liquid is not
    available the class skips explicitly instead of pretending the nav rendered.
    """

    @classmethod
    def setUpClass(cls):
        cls.ruby = shutil.which("ruby")
        if cls.ruby is None:
            raise unittest.SkipTest("Ruby is not installed; cannot render the Liquid nav")
        cls.liquid_env = find_liquid_env(cls.ruby)
        if cls.liquid_env is None:
            raise unittest.SkipTest(
                "Ruby Liquid is not available; set LIQUID_GEM_HOME to an existing "
                "gem home. The nav test is skipped, so the sidebar is unverified."
            )

        cls.pages = load_pages()
        cls.page_by_url = {page["url"]: page for page in cls.pages}
        missing = {
            "/docs/hardware.html",
            "/docs/en/hardware.html",
            "/docs/ioboard/hardware.html",
            "/docs/en/ioboard/hardware.html",
            "/docs/hardware/models.html",
            "/docs/en/hardware/models.html",
            "/docs/faq/install.html",
            "/docs/ioboard/troubleshooting.html",
            "/docs/quickstart/m4.html",
            "/docs/quickstart/m4l.html",
        } - set(cls.page_by_url)
        if missing:
            raise AssertionError(f"missing fixture pages: {sorted(missing)}")

        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp_dir.cleanup)
        cls.ruby_script = Path(cls.temp_dir.name) / "render_nav.rb"
        cls.ruby_script.write_text(RUBY_RENDERER, encoding="utf-8")
        cls.rendered = {}

    def render(self, url):
        if url not in self.rendered:
            page = self.page_by_url[url]
            payload = {
                "site": {"html_pages": self.pages},
                "page": page,
                "baseurl": BASEURL,
            }
            result = subprocess.run(
                [self.ruby, str(self.ruby_script), str(TEMPLATE)],
                input=json.dumps(payload, ensure_ascii=False),
                capture_output=True,
                text=True,
                env=self.liquid_env,
                timeout=30,
            )
            if result.returncode != 0:
                self.fail(
                    f"Liquid nav render failed for {url}:\n"
                    f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
                )
            self.assertIn('id="site-nav"', result.stdout, f"{url}: no site nav rendered")
            self.rendered[url] = result.stdout
        return self.rendered[url]

    def nav_root(self, html):
        root = parse_html(html)
        nav = find_first(root, "nav", node_id="site-nav")
        self.assertIsNotNone(nav, "rendered HTML has no #site-nav")
        return nav

    def top_items(self, html):
        nav = self.nav_root(html)
        lists = direct_children(nav, "ul", "nav-list")
        self.assertTrue(lists, "rendered site nav has no top-level list")
        return direct_children(lists[0], "li", "nav-list-item")

    def top_item(self, html, title, href_suffix):
        for item in self.top_items(html):
            link = link_of(item)
            if (
                link is not None
                and link.text().strip() == title
                and link.attrs.get("href", "").endswith(href_suffix)
            ):
                return item
        self.fail(f"top-level nav item not found: title={title!r} href=*{href_suffix}")

    def child_item(self, parent, title):
        for item in item_children(parent):
            link = link_of(item)
            if link is not None and link.text().strip() == title:
                return item
        self.fail(f"child nav item not found under {link_of(parent).text().strip()!r}: {title!r}")

    def assert_expander(self, item, label, expanded):
        button = button_of(item)
        self.assertIsNotNone(button, f"{link_of(item).text().strip()}: missing expander")
        self.assertEqual(button.attrs.get("aria-label"), label)
        self.assertEqual(button.attrs.get("aria-expanded"), "true" if expanded else "false")

    def assert_no_expander(self, item):
        self.assertIsNone(button_of(item), f"{link_of(item).text().strip()}: unexpected expander")

    def assert_active(self, item, expected, label):
        self.assertEqual(has_class(item, "active"), expected, label)

    def assert_current(self, item, expected):
        link = link_of(item)
        self.assertIsNotNone(link)
        self.assertEqual(has_class(link, "active"), expected, f"link active: {label_of(item)}")
        self.assertEqual(link.attrs.get("aria-current") == "page", expected, f"aria-current: {label_of(item)}")

    def assert_language_links(self, html, is_english):
        for link in find_all(self.nav_root(html), "a"):
            href = link.attrs.get("href", "")
            if not href.startswith(f"{BASEURL}/docs/"):
                continue
            if is_english:
                self.assertTrue(
                    href.startswith(f"{BASEURL}/docs/en/"),
                    f"English nav contains a non-English docs href: {href}",
                )
            else:
                self.assertFalse(
                    href.startswith(f"{BASEURL}/docs/en/"),
                    f"Chinese nav contains an English docs href: {href}",
                )

    def test_hardware_hierarchy_and_order_both_languages(self):
        cases = (
            (
                "/docs/hardware.html",
                "硬件系统",
                "/docs/hardware.html",
                "硬件系统 子菜单",
                HARDWARE_CHILDREN_ZH,
                IOBOARD_CHILDREN_ZH,
            ),
            (
                "/docs/en/hardware.html",
                "Hardware System",
                "/docs/en/hardware.html",
                "Hardware System submenu",
                HARDWARE_CHILDREN_EN,
                IOBOARD_CHILDREN_EN,
            ),
        )
        for url, title, href, label, children, io_children in cases:
            with self.subTest(url=url):
                html = self.render(url)
                top_titles = [link_of(item).text().strip() for item in self.top_items(html)]
                quick_start = "快速开始" if "docs/en/" not in url else "Quick Start"
                examples = "示例代码" if "docs/en/" not in url else "Examples"
                self.assertLess(top_titles.index(quick_start), top_titles.index(title))
                self.assertLess(top_titles.index(title), top_titles.index(examples))
                hardware = self.top_item(html, title, href)
                self.assert_active(hardware, True, f"{title} active on its landing page")
                self.assert_current(hardware, True)
                self.assert_expander(hardware, label, True)
                self.assertEqual(item_titles(hardware), children)
                io_board_href = (
                    f"{BASEURL}/docs/en/ioboard.html"
                    if "docs/en/" in url
                    else f"{BASEURL}/docs/ioboard.html"
                )
                io_board_hrefs = [
                    link.attrs.get("href", "")
                    for link in find_all(self.nav_root(html), "a")
                    if link.attrs.get("href", "") == io_board_href
                ]
                self.assertEqual(
                    len(io_board_hrefs),
                    1,
                    "IO Board should appear exactly once in the rendered nav",
                )

                io_board = self.child_item(hardware, "IO Board")
                self.assert_active(io_board, False, "IO Board must not be active on the hardware landing page")
                self.assert_current(io_board, False)
                self.assert_expander(io_board, "IO Board 子菜单" if "docs/en/" not in url else "IO Board submenu", False)
                self.assertEqual(item_titles(io_board), io_children)

                actuator_title = "执行器与传动" if "docs/en/" not in url else "Actuators and Transmission"
                actuator = self.child_item(hardware, actuator_title)
                self.assert_active(actuator, False, "actuator group must not be active on the hardware landing page")
                self.assert_current(actuator, False)
                self.assert_expander(
                    actuator,
                    "执行器与传动 子菜单" if "docs/en/" not in url else "Actuators and Transmission submenu",
                    False,
                )
                self.assertEqual(
                    item_titles(actuator),
                    ACTUATOR_CHILDREN_ZH if "docs/en/" not in url else ACTUATOR_CHILDREN_EN,
                )

    def test_ioboard_child_activates_two_levels_both_languages(self):
        cases = (
            (
                "/docs/ioboard/hardware.html",
                "硬件系统",
                "/docs/hardware.html",
                "硬件系统 子菜单",
                "IO Board 子菜单",
                "硬件与接口",
                "/docs/ioboard/hardware.html",
            ),
            (
                "/docs/en/ioboard/hardware.html",
                "Hardware System",
                "/docs/en/hardware.html",
                "Hardware System submenu",
                "IO Board submenu",
                "Hardware and Interfaces",
                "/docs/en/ioboard/hardware.html",
            ),
        )
        for url, top_title, top_href, top_label, io_label, child_title, child_href in cases:
            with self.subTest(url=url):
                html = self.render(url)
                hardware = self.top_item(html, top_title, top_href)
                self.assert_active(hardware, True, "Hardware System active on IO Board child")
                self.assert_expander(hardware, top_label, True)
                self.assert_current(hardware, False)
                self.assert_language_links(html, "docs/en/" in url)

                io_board = self.child_item(hardware, "IO Board")
                self.assert_active(io_board, True, "IO Board active on its child page")
                self.assert_expander(io_board, io_label, True)
                self.assert_current(io_board, False)

                current = None
                for item in item_children(io_board):
                    link = link_of(item)
                    if link is not None and link.attrs.get("href", "").endswith(child_href):
                        current = item
                    else:
                        self.assert_active(item, False, f"non-current grandchild {link_of(item).text().strip()}")
                        self.assert_current(item, False)
                self.assertIsNotNone(current, "current IO Board grandchild missing")
                self.assert_active(current, True, "current IO Board grandchild")
                self.assert_current(current, True)
                self.assertEqual(link_of(current).text().strip(), child_title)
                self.assertEqual(len(item_children(io_board)), 7)

    def test_release_children_are_listed_both_languages(self):
        cases = (
            (
                "/docs/release.html",
                "固件发布",
                "/docs/release.html",
                "固件发布 子菜单",
                RELEASE_CHILDREN_ZH,
            ),
            (
                "/docs/en/release.html",
                "Firmware Releases",
                "/docs/en/release.html",
                "Firmware Releases submenu",
                RELEASE_CHILDREN_EN,
            ),
        )
        for url, title, href, label, children in cases:
            with self.subTest(url=url):
                html = self.render(url)
                release = self.top_item(html, title, href)
                self.assert_active(release, True, f"{title} active on its landing page")
                self.assert_current(release, True)
                self.assert_expander(release, label, True)
                self.assertEqual(item_titles(release), children)

    def test_actuator_child_activates_three_levels_both_languages(self):
        cases = (
            (
                "/docs/hardware/actuation/types.html",
                "硬件系统",
                "/docs/hardware.html",
                "硬件系统 子菜单",
                "执行器与传动 子菜单",
                "类型与型号",
                "/docs/hardware/actuation/types.html",
            ),
            (
                "/docs/en/hardware/actuation/types.html",
                "Hardware System",
                "/docs/en/hardware.html",
                "Hardware System submenu",
                "Actuators and Transmission submenu",
                "Types and Models",
                "/docs/en/hardware/actuation/types.html",
            ),
        )
        for url, top_title, top_href, top_label, actuator_label, child_title, child_href in cases:
            with self.subTest(url=url):
                html = self.render(url)
                hardware = self.top_item(html, top_title, top_href)
                self.assert_active(hardware, True, "Hardware System active on actuator child")
                self.assert_expander(hardware, top_label, True)
                self.assert_current(hardware, False)
                self.assert_language_links(html, "docs/en/" in url)

                actuator = self.child_item(
                    hardware,
                    "执行器与传动" if "docs/en/" not in url else "Actuators and Transmission",
                )
                self.assert_active(actuator, True, "actuator group active on its child page")
                self.assert_expander(actuator, actuator_label, True)
                self.assert_current(actuator, False)

                current = None
                for item in item_children(actuator):
                    link = link_of(item)
                    if link is not None and link.attrs.get("href", "").endswith(child_href):
                        current = item
                    else:
                        self.assert_active(item, False, f"non-current grandchild {link_of(item).text().strip()}")
                        self.assert_current(item, False)
                self.assertIsNotNone(current, "current actuator grandchild missing")
                self.assert_active(current, True, "current actuator grandchild")
                self.assert_current(current, True)
                self.assertEqual(link_of(current).text().strip(), child_title)
                self.assertEqual(len(item_children(actuator)), 4)

    def test_hardware_direct_child_does_not_expand_ioboard_both_languages(self):
        cases = (
            ("/docs/hardware/models.html", "硬件系统", "/docs/hardware.html", "机型与设备参数", "IO Board 子菜单"),
            (
                "/docs/en/hardware/models.html",
                "Hardware System",
                "/docs/en/hardware.html",
                "Models and Device Parameters",
                "IO Board submenu",
            ),
        )
        for url, top_title, top_href, child_title, io_label in cases:
            with self.subTest(url=url):
                html = self.render(url)
                hardware = self.top_item(html, top_title, top_href)
                self.assert_active(hardware, True, "Hardware System active on direct child")
                self.assert_expander(hardware, "硬件系统 子菜单" if "docs/en/" not in url else "Hardware System submenu", True)

                models = self.child_item(hardware, child_title)
                self.assert_active(models, True, "direct hardware child active")
                self.assert_current(models, True)
                self.assert_no_expander(models)

                io_board = self.child_item(hardware, "IO Board")
                self.assert_active(io_board, False, "IO Board must stay collapsed on a hardware direct child")
                self.assert_expander(io_board, io_label, False)
                for item in item_children(io_board):
                    self.assert_active(item, False, "IO Board grandchild must not be active")
                    self.assert_current(item, False)

    def test_faq_same_title_does_not_cross_link(self):
        html = self.render("/docs/faq/install.html")
        faq = self.top_item(html, "常见问题", "/docs/faq.html")
        hardware = self.top_item(html, "硬件系统", "/docs/hardware.html")
        self.assert_active(faq, True, "FAQ active on FAQ child")
        self.assert_expander(faq, "常见问题 子菜单", True)
        self.assert_active(hardware, False, "Hardware System must not be active on FAQ")
        faq_targets = {
            link_of(item).attrs.get("href", "")
            for item in item_children(faq)
            if link_of(item) is not None
        }
        self.assertNotIn(
            f"{BASEURL}/docs/ioboard/troubleshooting.html",
            faq_targets,
            "IO Board troubleshooting (same title 常见问题) must not be attached to FAQ",
        )

        html = self.render("/docs/ioboard/troubleshooting.html")
        faq = self.top_item(html, "常见问题", "/docs/faq.html")
        hardware = self.top_item(html, "硬件系统", "/docs/hardware.html")
        io_board = self.child_item(hardware, "IO Board")
        self.assert_active(faq, False, "FAQ must not be active on an IO Board troubleshooting page")
        self.assert_active(hardware, True, "Hardware System active on IO Board troubleshooting")
        self.assert_active(io_board, True, "IO Board active on its troubleshooting page")
        current = None
        for item in item_children(io_board):
            if link_of(item).attrs.get("href", "").endswith("/docs/ioboard/troubleshooting.html"):
                current = item
        self.assertIsNotNone(current)
        self.assert_active(current, True, "same-title IO Board grandchild active")
        self.assert_current(current, True)
        self.assertEqual(link_of(current).text().strip(), "常见问题")

    def test_quickstart_m4_prefix_does_not_cross_activate(self):
        for url, quickstart_title, href, m4_title, m4l_title in (
            ("/docs/quickstart/m4l.html", "快速开始", "/docs/quickstart.html", "M4 机器人", "M4L 机器人"),
            ("/docs/quickstart/m4.html", "快速开始", "/docs/quickstart.html", "M4 机器人", "M4L 机器人"),
            ("/docs/en/quickstart/m4l.html", "Quick Start", "/docs/en/quickstart.html", "M4 Robot", "M4L Robot"),
        ):
            with self.subTest(url=url):
                html = self.render(url)
                quickstart = self.top_item(html, quickstart_title, href)
                self.assert_active(quickstart, True, "Quick Start active")
                m4 = self.child_item(quickstart, m4_title)
                m4l = self.child_item(quickstart, m4l_title)
                if url.endswith("/m4l.html"):
                    self.assert_active(m4, False, "M4 must not be active on M4L")
                    self.assert_current(m4, False)
                    self.assert_active(m4l, True, "M4L active on M4L")
                    self.assert_current(m4l, True)
                else:
                    self.assert_active(m4, True, "M4 active on M4")
                    self.assert_current(m4, True)
                    self.assert_active(m4l, False, "M4L must not be active on M4")
                    self.assert_current(m4l, False)
                # Quick Start children have no grandchildren; no M4/M4L submenu should be invented.
                self.assert_no_expander(m4)
                self.assert_no_expander(m4l)

    def test_existing_sections_and_bilingual_filtering(self):
        html = self.render("/docs/faq/install.html")
        self.assert_language_links(html, False)
        hardware = self.top_item(html, "硬件系统", "/docs/hardware.html")
        self.assert_active(hardware, False, "Hardware System inactive on FAQ")
        quickstart = self.top_item(html, "快速开始", "/docs/quickstart.html")
        self.assert_active(quickstart, False, "Quick Start inactive on FAQ")
        self.assertEqual(len(item_children(quickstart)), 5)
        self.assertEqual([link_of(item).attrs.get("href").rsplit("/", 1)[-1] for item in item_children(quickstart)],
                         ["flash_image.html", "firmware_install.html", "firmware_update.html", "m4.html", "m4l.html"])
        for item in item_children(quickstart):
            self.assert_no_expander(item)
        faq = self.top_item(html, "常见问题", "/docs/faq.html")
        self.assertEqual(len(item_children(faq)), 8)
        for item in item_children(faq):
            self.assert_no_expander(item)

        html = self.render("/docs/en/faq/install.html")
        self.assert_language_links(html, True)
        hardware = self.top_item(html, "Hardware System", "/docs/en/hardware.html")
        self.assert_active(hardware, False, "Hardware System inactive on English FAQ")
        quickstart = self.top_item(html, "Quick Start", "/docs/en/quickstart.html")
        self.assert_active(quickstart, False, "Quick Start inactive on English FAQ")
        self.assertEqual(len(item_children(quickstart)), 5)
        faq = self.top_item(html, "FAQ", "/docs/en/faq.html")
        self.assert_active(faq, True, "FAQ active on English FAQ child")
        self.assertEqual(len(item_children(faq)), 8)
        for item in item_children(faq):
            self.assert_no_expander(item)

    def test_existing_task_and_reference_sections_remain_active(self):
        cases = (
            (
                "/docs/tasks/forward_walk_passive.html",
                "任务描述",
                "/docs/tasks.html",
                "参考指南",
                "/docs/reference.html",
            ),
            (
                "/docs/reference/config_file.html",
                "参考指南",
                "/docs/reference.html",
                "任务描述",
                "/docs/tasks.html",
            ),
            (
                "/docs/en/tasks/forward_walk_passive.html",
                "Task Description",
                "/docs/en/tasks.html",
                "Reference Guide",
                "/docs/en/reference.html",
            ),
            (
                "/docs/en/reference/config_file.html",
                "Reference Guide",
                "/docs/en/reference.html",
                "Task Description",
                "/docs/en/tasks.html",
            ),
        )
        for url, active_title, active_href, inactive_title, inactive_href in cases:
            with self.subTest(url=url):
                html = self.render(url)
                active = self.top_item(html, active_title, active_href)
                self.assert_active(active, True, f"{active_title} active on its detail page")
                self.assert_expander(
                    active,
                    f"{active_title} 子菜单" if "docs/en/" not in url else f"{active_title} submenu",
                    True,
                )
                inactive = self.top_item(html, inactive_title, inactive_href)
                self.assert_active(inactive, False, f"{inactive_title} inactive on {active_title} detail page")
                hardware = self.top_item(
                    html,
                    "硬件系统" if "docs/en/" not in url else "Hardware System",
                    "/docs/hardware.html" if "docs/en/" not in url else "/docs/en/hardware.html",
                )
                self.assert_active(hardware, False, "Hardware System inactive outside its section")

    def test_aria_labels_are_localized(self):
        zh = self.render("/docs/hardware.html")
        hardware = self.top_item(zh, "硬件系统", "/docs/hardware.html")
        self.assert_expander(hardware, "硬件系统 子菜单", True)
        io_board = self.child_item(hardware, "IO Board")
        self.assert_expander(io_board, "IO Board 子菜单", False)
        for button in find_all(self.nav_root(zh), "button", "nav-list-expander"):
            label = button.attrs.get("aria-label", "")
            self.assertTrue(label.endswith("子菜单"), f"unlocalized Chinese expander: {label!r}")
            self.assertNotIn("submenu", label)

        en = self.render("/docs/en/hardware.html")
        hardware = self.top_item(en, "Hardware System", "/docs/en/hardware.html")
        self.assert_expander(hardware, "Hardware System submenu", True)
        io_board = self.child_item(hardware, "IO Board")
        self.assert_expander(io_board, "IO Board submenu", False)
        for button in find_all(self.nav_root(en), "button", "nav-list-expander"):
            label = button.attrs.get("aria-label", "")
            self.assertTrue(label.endswith("submenu"), f"unlocalized English expander: {label!r}")
            self.assertNotIn("子菜单", label)


def label_of(item):
    link = link_of(item)
    return link.text().strip() if link is not None else "?"


if __name__ == "__main__":
    unittest.main()
