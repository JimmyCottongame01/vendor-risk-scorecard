from volume_comparison import volume_comparison


def test_covers_2016_to_2026():
    t = volume_comparison()
    assert len(t) == 132
    assert t.index[0] == "2016-01"
    assert t.index[-1] == "2026-12"


def test_2025_is_the_baseline():
    t = volume_comparison()
    base_year = t.loc["2025-01":"2025-12", ["nvd_all_x", "own_x", "azure_linux_x"]].mean()
    assert abs(base_year - 1.0).max() < 0.05


def test_october_2026_matches_hand_check():
    t = volume_comparison()
    assert t.loc["2026-10", "nvd_all"] == 17481
    assert t.loc["2026-10", "own"] == 2219


def test_missing_months_stay_blank():
    t = volume_comparison()
    assert t.loc["2016-02", "own"] != t.loc["2016-02", "own"]
    assert t.loc["2016-03", "own"] != t.loc["2016-03", "own"]


def test_azure_linux_column_matches_hand_check():
    t = volume_comparison()
    assert t.loc["2026-12", "azure_linux"] == 1752
    assert t.loc["2016-02", "azure_linux"] != t.loc["2016-02", "azure_linux"]
