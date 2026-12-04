# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 초기 물건 수와 목록을 읽어 보세요.
n = int(input()) # 초기 물건 수 0 <= n <= 20
items = input().split() # 총 아이템 리스트
# 2) 추가, 삽입, 제거, 확인에 필요한 값을 읽어 보세요.
append_value = int(input()) # 줄 끝에 추가할 정수
insert_index, insert_value = map(int, input().split()) # 넣을 위치, 정수 넣을 때 
                                                       #넣을 위치 -1
remove_value = int(input()) # 제거할 정수값
query_value = int(input()) # 포함 여부 확인할 정수
# 3) 목록을 바꾸고 확인 결과와 합계를 준비해 보세요.
insert_value = items.append(append_value) # 줄 끝에 정수 추가하기





# TODO: 목록을 바꾸고, 포함 여부와 합계를 담으세요.
result = ...
# 4) 정해진 형식으로 결과를 출력해 보세요.
print(result)
