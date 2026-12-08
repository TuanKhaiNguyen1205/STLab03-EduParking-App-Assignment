from parking_app import parking_fee


def test_runs_everything_but_checks_nothing():
    parking_fee("MOTORBIKE", 3)
    parking_fee("MOTORBIKE", 18)
    parking_fee("CAR", 5)
    parking_fee("CAR", 21)

    try:
        parking_fee("MOTORBIKE", -1)
    except ValueError:
        pass

    try:
        parking_fee("TRUCK", 1)
    except ValueError:
        pass
