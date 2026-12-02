# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 표지 한 줄을 입력받습니다.
raw = input()
# 2) 공백 정리와 대소문자 변환, 판정 결과를 준비해 보세요.
clean = raw.strip()
up = clean.upper()
low = clean.lower()
def a(clean):
  if clean.isalnum():
    return "사용 가능"
  else:
    return "다시 입력"

# TODO: 정리한 표지와 판정 결과를 만들어요.
result = f"대문자: {up}\n소문자: {low}\n표지 판정: {a(clean)}"
# 3) 안내된 형식으로 결과를 출력해 보세요.
print(result)
