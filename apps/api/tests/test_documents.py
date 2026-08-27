from app.services.file_validation import safe_name


def test_safe_name_strips_path_and_unsafe_characters():
    assert safe_name("../../weird<script>.pdf") == "weird_script_.pdf"
