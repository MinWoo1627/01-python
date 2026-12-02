# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 문장과 찾을 낱말을 차례로 읽어요.
sentence = input()
keyword = input()
a = len(sentence.split())
first = sentence.find(keyword)
last = sentence.rfind(keyword)
def in_the():
  if keyword in sentence:
    return "예"
  else:
    return "아니오"

# TODO: 단어 수와 낱말의 위치, 포함 여부를 구해 보세요.
result = f"단어 수: {a}\n첫 위치: {first}\n마지막 위치: {last}\n포함 여부: {in_the()}"
# 2) 완성한 결과를 출력해요.
print(result)
