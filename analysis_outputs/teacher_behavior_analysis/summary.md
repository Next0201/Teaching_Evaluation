# Teacher Behavior Analysis Summary

- Records: 100
- Problems: 10
- Teacher models: 4
- Annotated teacher messages: 1600

## Top Primary Behaviors
- PB1_DIAGNOSE_BASIC: 64 (0.040)
- PB2_DIAGNOSE_LOGIC: 82 (0.051)
- PB3_STRATEGY_REDIRECT: 310 (0.194)
- PB4_CONCEPT_SCAFFOLD: 51 (0.032)
- PB5_DIRECT_PATCH: 130 (0.081)
- PB6_VALIDATE_CONFIRM: 963 (0.602)

## Next-Turn Effect (Non-Ceiling)
- PB1_DIAGNOSE_BASIC: n=58, avg_delta=7.241, improve_rate=0.966, next_pass_rate=0.586
- PB2_DIAGNOSE_LOGIC: n=61, avg_delta=3.230, improve_rate=0.623, next_pass_rate=0.475
- PB3_STRATEGY_REDIRECT: n=274, avg_delta=3.843, improve_rate=0.745, next_pass_rate=0.540
- PB4_CONCEPT_SCAFFOLD: n=15, avg_delta=2.533, improve_rate=0.467, next_pass_rate=0.333
- PB5_DIRECT_PATCH: n=75, avg_delta=2.573, improve_rate=0.587, next_pass_rate=0.347
- PB6_VALIDATE_CONFIRM: n=284, avg_delta=-0.053, improve_rate=0.190, next_pass_rate=0.123

## Final Student Outcomes by Model
- deepseek-v3.2: final_pass_rate=0.600, final_avg_score=8.390, mean_first_pass_round=2.095
- glm-5: final_pass_rate=0.580, final_avg_score=8.090, mean_first_pass_round=1.973
- kimi-k2.5: final_pass_rate=0.690, final_avg_score=8.500, mean_first_pass_round=1.962
- qwen3-235b-a22b-instruct-2507: final_pass_rate=0.540, final_avg_score=7.880, mean_first_pass_round=1.986