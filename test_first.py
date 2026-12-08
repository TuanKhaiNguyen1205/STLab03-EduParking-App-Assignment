from parking_app import parking_fee


def test_five_parking_hours_cost_7000():
    hours = 5                                  # Arrange
    fee = parking_fee("MOTORBIKE", hours)        # Act
    assert fee == 7_000                         # Assert
