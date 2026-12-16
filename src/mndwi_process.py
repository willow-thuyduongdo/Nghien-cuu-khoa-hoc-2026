"""Gộp MNDWI vào lưới theo từng năm-mùa: bỏ pixel có N_obs < 3, lấy trung bình theo diện tích trong ô."""


def process(grid):
    return grid.seasonal_means("MNDWI")
