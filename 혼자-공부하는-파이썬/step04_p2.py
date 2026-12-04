# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 요일, 시각, 회원 여부를 차례로 읽습니다.
weekday = int(input())
hour = int(input())
member = int(input())
# 2) 운영 시간과 요금에 맞는 결과를 정해 보세요.
if 1 <= weekday <= 5 :
  if 9 <= hour <= 20:
    if member == 1 and hour < 12:
      print("요금: 7000원")
    elif member == 1 and hour >= 12:
      print("요금: 8000원")
    elif member == 0 and hour < 12:
      print("요금: 9000원")
    elif member == 0 and hour >= 12:
      print("요금: 10000원")
  else:
    print("운영 종료")
else:
  if 10 <= hour <= 17:
    if member == 1 and hour < 12:
      print("요금: 9000원")
    elif member == 1 and hour >= 12:
      print("요금: 10000원")
    elif member == 0 and hour < 12:
      print("요금: 11000원")
    elif member ==0 and hour >= 12:
      print("요금: 12000원")
  else:
    print("운영 종료")
      
# TODO: 운영 여부와 할인 조건을 확인하세요.

# 3) 요금 또는 운영 결과를 출력합니다.

