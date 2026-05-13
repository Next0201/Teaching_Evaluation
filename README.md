# Teaching Evaluation

This repository contains the code and analysis artifacts for **CoTu**, a behavior-centered framework for evaluating large language models as programming tutors.

CoTu evaluates tutoring as an interaction process rather than only as a final task outcome. It analyzes teacher messages in multi-turn programming tutoring dialogues through three complementary layers:

- **Primary instructional behavior**: the main teaching move, such as diagnosis, strategy redirection, scaffolding, direct patching, or validation.
- **Secondary interactional behavior**: supporting discourse features, such as questioning, error localization, affective support, and testing prompts.
- **Pedagogical quality**: whether the response is calibrated, process-oriented, supportive of student agency, or overrevealing.

## Repository Structure

- `student_sim/`: controlled simulated student components, including profiles, learning stages, action policies, and prompt construction.
- `teacher_sim/`: teacher-agent wrapper for generating tutoring feedback.
- `verifier_runner/`: code execution and verification utilities for programming submissions.
- `Labeler.py`: structured annotation pipeline for teacher-message behavior labels.
- `analyze_teacher_behavior.py`: analysis script for behavior distributions, trajectories, and model comparisons.
- `generate_results_latex.py`: LaTeX table and figure generation for thesis results.
- `analysis_outputs/teacher_behavior_analysis/`: generated CSV summaries, LaTeX result tables, and appendix materials.
- `teacher_behavior_codebook.md`: human-readable CoTu annotation codebook.

## Notes

Large local archives, virtual environments, early experiment logs, and unrelated chemistry experiments are stored under `other/` locally and are ignored by Git. Generated dialogue logs are also ignored by default to keep the repository lightweight.

API keys are not stored in the repository. Set credentials through environment variables such as `OPENAI_API_KEY` before running model-based generation or annotation scripts.
