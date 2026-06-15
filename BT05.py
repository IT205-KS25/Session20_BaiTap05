import logging

# CẤU HÌNH LOGGING

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("fantasy_league.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# DỮ LIỆU MẪU

players = [
    {
        "player_id":       "T101",
        "name":            "Faker",
        "market_value":    5000,
        "fan_tokens":      1500,
        "match_points":    0,
        "form_multiplier": 1.0
    },
    {
        "player_id":       "GEN01",
        "name":            "Chovy",
        "market_value":    4800,
        "fan_tokens":      800,
        "match_points":    500,
        "form_multiplier": 1.2
    },
    {
        "player_id":       "DRX01",
        "name":            "Deft",
        "market_value":    3000,
        "fan_tokens":      0,
        "match_points":    0,
        "form_multiplier": 0.8
    }
]

# Hàm phụ trợ: Tìm tuyển thủ theo ID
def find_player_by_id(players: list, player_id: str) -> int:
    """
    Tìm index của tuyển thủ trong danh sách theo mã ID.

    Args:
        players (list): Danh sách dict tuyển thủ.
        player_id (str): Mã tuyển thủ cần tìm (đã chuẩn hóa hoa).

    Returns:
        int: Index của tuyển thủ, hoặc -1 nếu không tìm thấy.
    """
    for index, player in enumerate(players):
        if player.get("player_id") == player_id:
            return index
    return -1

# Hàm phụ trợ: Tính token thực nhận sau phí 10%
def calc_actual_withdrawal(withdraw_amount: float) -> float:
    """
    Tính số token thực nhận sau khi trừ 10% phí giao dịch.

    Args:
        withdraw_amount (float): Số token muốn rút.

    Returns:
        float: Số token thực nhận.

    Raises:
        ValueError: Nếu withdraw_amount là số âm hoặc bằng 0.
    """
    if withdraw_amount <= 0:
        raise ValueError("Số token rút phải là số dương.")
    return withdraw_amount * 0.9

# Hàm phụ trợ: Xác định trạng thái đầu tư
def get_investment_status(fan_tokens: int) -> str:
    """
    Trả về trạng thái đầu tư dựa trên số fan_tokens.

    Args:
        fan_tokens (int): Số fan token hiện có.

    Returns:
        str: Chuỗi trạng thái đầu tư.
    """
    if fan_tokens == 0:
        return "Chưa có người đầu tư"
    elif fan_tokens <= 1000:
        return "Đang thu hút"
    else:
        return "Tuyển thủ Hot"

# CHỨC NĂNG 1: Xem Sàn Giao Dịch Tuyển Thủ
def display_market(players: list) -> None:
    """
    Hiển thị toàn bộ sàn giao dịch tuyển thủ dạng bảng.

    Args:
        players (list): Danh sách dict tuyển thủ.
    """
    if not players:
        print("Sàn giao dịch hiện chưa có tuyển thủ nào.")
        logger.info("User viewed the player market.")
        return

    print("\n--- SÀN GIAO DỊCH TUYỂN THỦ ---")
    print(
        f"{'ID':<8} | {'Tên':<10} | {'Giá trị':>8} | "
        f"{'Fan Token':>9} | {'Điểm':>6} | {'Hệ số':>6} | Trạng thái"
    )
    print("-" * 80)

    for player in players:
        # Bẫy 3: Dùng .get() để tránh KeyError nếu thiếu key
        player_id    = player.get("player_id",       "N/A")
        name         = player.get("name",            "Unknown")
        market_value = player.get("market_value",    0)
        fan_tokens   = player.get("fan_tokens",      0)
        match_points = player.get("match_points",    0)
        multiplier   = player.get("form_multiplier", 1.0)
        status       = get_investment_status(fan_tokens)

        print(
            f"{player_id:<8} | {name:<10} | {market_value:>8,} | "
            f"{fan_tokens:>9,} | {match_points:>6} | {multiplier:>6} | {status}"
        )

    logger.info("User viewed the player market.")

# CHỨC NĂNG 2: Đầu tư Fan Token
def invest_tokens(players: list) -> None:
    """
    Cho phép fan đầu tư token vào tuyển thủ.
    Bẫy lỗi nhập chữ, số âm, hoặc mã không tồn tại.

    Args:
        players (list): Danh sách dict tuyển thủ.
    """
    print("\n--- ĐẦU TƯ FAN TOKEN ---")

    # Bẫy 2: Chuẩn hóa mã ID
    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    index = find_player_by_id(players, player_id)

    if index == -1:
        print("Không tìm thấy tuyển thủ!")
        logger.warning(f"Invest failed - Player {player_id} not found")
        return

    while True:
        try:
            amount = int(input("Nhập số token muốn đầu tư: ").strip())

            if amount <= 0:
                print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
                continue

            break

        except ValueError:
            print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
            logger.warning("Invalid token input while investing")

    players[index]["fan_tokens"] += amount

    player = players[index]
    print(f"\nThành công: Đã đầu tư {amount} token vào tuyển thủ {player_id}.")
    print(f"Số Fan Token hiện tại của {player['name']}: {player['fan_tokens']:,}")
    logger.info(f"Invested {amount} tokens into {player_id}")

# CHỨC NĂNG 3: Rút vốn (Hoàn trả Token)
def withdraw_tokens(players: list) -> None:
    """
    Cho phép fan rút token đã đầu tư, trừ 10% phí giao dịch.
    fan_tokens của tuyển thủ bị trừ đúng bằng số token rút (trước phí).

    Args:
        players (list): Danh sách dict tuyển thủ.
    """
    print("\n--- RÚT VỐN FAN TOKEN ---")

    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    index = find_player_by_id(players, player_id)

    if index == -1:
        print("Không tìm thấy tuyển thủ!")
        logger.warning(f"Withdraw failed - Player {player_id} not found")
        return

    player = players[index]

    while True:
        try:
            amount = int(input("Nhập số token muốn rút: ").strip())

            if amount <= 0:
                print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
                continue

            break

        except ValueError:
            print("Số token phải là số nguyên dương. Vui lòng nhập lại.")

    # Kiểm tra vượt quá số token hiện có
    if amount > player["fan_tokens"]:
        print("Không thể rút. Số token muốn rút vượt quá số Fan Token hiện có.")
        print(f"Fan Token hiện có của {player['name']}: {player['fan_tokens']:,}")
        logger.warning("Withdraw failed - Amount exceeds current fan tokens")
        return

    # Bẫy 1 (Debug logic): trừ đúng "số token rút" vào fan_tokens của tuyển thủ
    # KHÔNG trừ số token thực nhận — tránh lỗi logic ẩn
    actual_received = calc_actual_withdrawal(amount)
    player["fan_tokens"] -= amount

    print(f"\nThành công: Đã rút {amount} token khỏi tuyển thủ {player_id}.")
    print(f"Phí giao dịch 10%: {amount * 0.1} token")
    print(f"Số token thực nhận về ví: {actual_received} token")
    print(f"Fan Token còn lại của {player['name']}: {player['fan_tokens']:,}")
    logger.info(f"Withdrawn {amount} tokens from {player_id}. Actual received: {actual_received}")

# CHỨC NĂNG 4: Biến động phong độ
def update_form(players: list) -> None:
    """
    Cập nhật hệ số phong độ của tuyển thủ (giới hạn 0.5 - 2.5).
    Bẫy lỗi nhập chữ và giá trị ngoài giới hạn.

    Args:
        players (list): Danh sách dict tuyển thủ.
    """
    print("\n--- CẬP NHẬT HỆ SỐ PHONG ĐỘ ---")

    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    index = find_player_by_id(players, player_id)

    if index == -1:
        print("Không tìm thấy tuyển thủ!")
        logger.warning(f"Update form failed - Player {player_id} not found")
        return

    player = players[index]

    while True:
        try:
            new_multiplier = float(
                input("Nhập hệ số phong độ mới (0.5 - 2.5): ").strip()
            )

            if new_multiplier < 0.5 or new_multiplier > 2.5:
                print("Hệ số phong độ chỉ được nằm trong khoảng 0.5 đến 2.5.")
                continue

            break

        except ValueError:
            print("Hệ số phong độ phải là số thực. Vui lòng nhập lại.")

    player["form_multiplier"] = new_multiplier
    print(f"\nThành công: Đã cập nhật hệ số phong độ cho {player['name']}.")
    print(f"Hệ số mới: x{new_multiplier}")
    logger.info(f"Updated form multiplier for {player_id} to {new_multiplier}")

# CHỨC NĂNG 5: Chấm điểm sau trận đấu
def calculate_match_points(players: list) -> None:
    """
    Tính và cộng dồn điểm trận cho tuyển thủ dựa trên hệ số phong độ.
    Điểm thực nhận = Điểm gốc * form_multiplier.

    Args:
        players (list): Danh sách dict tuyển thủ.
    """
    print("\n--- CHẤM ĐIỂM SAU TRẬN ĐẤU ---")

    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    index = find_player_by_id(players, player_id)

    if index == -1:
        print("Không tìm thấy tuyển thủ!")
        logger.warning(f"Score failed - Player {player_id} not found")
        return

    player = players[index]

    while True:
        try:
            base_points = int(input("Nhập điểm gốc của trận đấu: ").strip())

            if base_points < 0:
                print("Điểm gốc không được âm. Vui lòng nhập lại.")
                continue

            break

        except ValueError:
            print("Điểm gốc phải là số nguyên. Vui lòng nhập lại.")

    actual_points = base_points * player["form_multiplier"]
    player["match_points"] += actual_points

    print(
        f"\n>> Tuyển thủ {player['name']} nhận được {actual_points} điểm "
        f"(Hệ số x{player['form_multiplier']})."
    )
    print(f"Tổng điểm: {player['match_points']}")
    logger.info(f"Added {actual_points} match points to {player_id}")


def main() -> None:
    """Vòng lặp chính của chương trình."""
    logger.info("Hệ thống Rikkei Esports Fantasy khởi động.")

    while True:
        print("\n===== HỆ THỐNG RIKKEI ESPORTS FANTASY =====")
        print("1. Xem Sàn Giao Dịch Tuyển Thủ")
        print("2. Đầu tư Fan Token")
        print("3. Rút vốn (Hoàn trả Token)")
        print("4. Biến động phong độ (Cập nhật hệ số)")
        print("5. Chấm điểm sau trận đấu")
        print("6. Thoát hệ thống")
        print("=" * 46)
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                display_market(players)
            case "2":
                invest_tokens(players)
            case "3":
                withdraw_tokens(players)
            case "4":
                update_form(players)
            case "5":
                calculate_match_points(players)
            case "6":
                print("Đóng hệ thống Rikkei Esports Fantasy.")
                logger.info("System shutdown.")
                break
            case _:
                print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 6.")
                logger.warning("Invalid menu choice selected.")


# KHỞI CHẠY
if __name__ == "__main__":
    main()