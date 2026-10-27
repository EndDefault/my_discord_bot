import time
from functools import wraps

def time_checker(func):
    @wraps(func)  # 원래 함수의 이름과 메타데이터를 유지해줍니다.
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()  # 1. 함수 실행 직전 시간 측정
        print(f"================================= {func.__name__} 실행 =================================")

        result = func(*args, **kwargs)   # 2. 원래 함수 실행 (return 값 보관)
        
        end_time = time.perf_counter()    # 3. 함수 완료 직후 시간 측정
        print(f"[{func.__name__}] 실행 시간: {end_time - start_time:.1f}초")
        
        return result                     # 4. 보관했던 return 값 반환
    return wrapper