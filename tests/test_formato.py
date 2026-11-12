from comprimir_pdf.formato import tamano_legible

def test_bytes():
    assert tamano_legible(500) == "500.0B"

def test_kilobytes():
    assert tamano_legible(2048) == "2.0KB"

def test_megabytes():
    assert tamano_legible(5 * 1024 * 1024) == "5.0MB"