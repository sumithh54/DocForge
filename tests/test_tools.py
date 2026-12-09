"""Tests for the /api/tools endpoint."""
from app.config import SUPPORTED_TOOLS
from app.utils import get_file_extension


def test_list_tools_returns_all_tools(client, test_redis):
    """The tools endpoint should return all configured tools."""
    response = client.get("/api/tools")
    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    tool_names = [t["name"] for t in data["tools"]]
    assert sorted(tool_names) == sorted(SUPPORTED_TOOLS)
    assert "rotate" in tool_names  # new tool we added


def test_list_tools_structure(client, test_redis):
    """Each tool entry should have the required fields."""
    response = client.get("/api/tools")
    assert response.status_code == 200
    data = response.json()
    for tool in data["tools"]:
        assert "name" in tool
        assert "label" in tool
        assert "description" in tool
        assert "icon" in tool
        assert "color" in tool


def test_list_tools_has_ten_tools(client, test_redis):
    """We expect 10 tools: merge, split, compress, pdf-to-jpg, jpg-to-pdf,
    word-to-pdf, pdf-to-word, protect, rotate, ocr."""
    response = client.get("/api/tools")
    assert response.status_code == 200
    data = response.json()
    assert len(data["tools"]) == 10


def test_get_file_extension_normal():
    """get_file_extension should return the extension without leading dot."""
    assert get_file_extension("doc.pdf") == "pdf"
    assert get_file_extension("image.JPG") == "jpg"
    assert get_file_extension("photo.jpeg") == "jpg"
    assert get_file_extension("pic.png") == "png"
    assert get_file_extension("doc.docx") == "docx"
