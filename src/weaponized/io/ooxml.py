"""Read archived XLSX cell values without evaluating formulas or external links."""

from dataclasses import dataclass
from pathlib import PurePosixPath
import re
from xml.etree import ElementTree
from zipfile import ZipFile


MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CELL_REF = re.compile(r"([A-Z]+)([1-9][0-9]*)\Z")


@dataclass(frozen=True)
class Sheet:
    name: str
    path: str
    state: str


def _rich_text(node):
    if node is None:
        return ""
    fragments = node.findall(f"./{{{MAIN}}}t") + node.findall(f"./{{{MAIN}}}r/{{{MAIN}}}t")
    return "".join(fragment.text or "" for fragment in fragments)


class Workbook:
    """Resolve only local worksheet members and preserve exact stored cell text."""

    def __init__(self, path):
        self.path = path
        with ZipFile(path) as archive:
            self.external_parts = tuple(name for name in archive.namelist() if name.startswith("xl/externalLinks/"))
            relationships = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
            members = {}
            for relation in relationships:
                if (relation.attrib["Type"].endswith("/worksheet")
                        and relation.get("TargetMode", "Internal") == "Internal"):
                    target = PurePosixPath(relation.attrib["Target"])
                    resolved = target.relative_to("/") if target.is_absolute() else PurePosixPath("xl") / target
                    if ".." in resolved.parts or resolved.parts[:2] != ("xl", "worksheets"):
                        raise ValueError("Unexpected worksheet location in XLSX")
                    members[relation.attrib["Id"]] = str(resolved)
            base = ElementTree.fromstring(archive.read("xl/workbook.xml"))
            self.sheets = tuple(Sheet(sheet.attrib["name"], members[sheet.attrib[f"{{{REL}}}id"]],
                                      sheet.get("state", "visible"))
                                for sheet in base.findall(f"./{{{MAIN}}}sheets/{{{MAIN}}}sheet"))
            self._strings = ()
            if "xl/sharedStrings.xml" in archive.namelist():
                strings = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
                self._strings = tuple(_rich_text(string) for string in strings)
            self.properties = {}
            if "docProps/core.xml" in archive.namelist():
                core = ElementTree.fromstring(archive.read("docProps/core.xml"))
                self.properties = {node.tag.rsplit("}", 1)[-1]: node.text for node in core}

    def rows(self, name):
        """Yield original row numbers and local cells in document order."""
        sheet = next((sheet for sheet in self.sheets if sheet.name == name), None)
        if sheet is None:
            raise KeyError(name)
        with ZipFile(self.path) as archive, archive.open(sheet.path) as stream:
            for _, row in ElementTree.iterparse(stream, events=("end",)):
                if row.tag != f"{{{MAIN}}}row":
                    continue
                number = int(row.attrib["r"])
                cells = {}
                for cell in row.findall(f"./{{{MAIN}}}c"):
                    address = CELL_REF.fullmatch(cell.attrib["r"])
                    if address is None or int(address[2]) != number or address[1] in cells:
                        raise ValueError("Invalid or duplicate worksheet cell coordinate")
                    value = cell.findtext(f"./{{{MAIN}}}v")
                    kind = cell.get("t")
                    if kind == "s" and value is not None:
                        value = self._strings[int(value)]
                    elif kind == "inlineStr":
                        value = _rich_text(cell.find(f"./{{{MAIN}}}is"))
                    if value is not None and value != "":
                        cells[address[1]] = value
                if cells:
                    yield number, cells
                row.clear()
