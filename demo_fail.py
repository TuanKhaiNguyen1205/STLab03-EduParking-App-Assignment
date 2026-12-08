from parking_app import parking_fee


def test_wrong_expected_on_purpose():
    assert parking_fee("MOTORBIKE", 8) == 10_000
    # Cố tình kỳ vọng sai: đúng phải là 13_000
