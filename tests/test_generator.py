"""The generator must create exactly the same files again."""

import generate_data
import pytest
import verify_raw_data

FILES = ["sales.csv", "products.csv", "stores.csv", "targets.csv"]


@pytest.fixture(scope="module")
def new_folder(tmp_path_factory):
    """Run the generator once, in a temporary folder."""
    folder = tmp_path_factory.mktemp("generated")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(generate_data, "RAW_FOLDER", folder)
        generate_data.main()
    return folder


@pytest.mark.parametrize("file_name", FILES)
def test_same_file(new_folder, file_name):
    assert (new_folder / file_name).read_bytes() == (verify_raw_data.RAW_FOLDER / file_name).read_bytes()
