from app.ai.agents.base import BaseAgent

class InterviewQuestionAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Interview Question Agent"

    @property
    def system_prompt(self) -> str:
        return """
        You are an expert Hiring Manager and Interview Architect.
        Your task is to analyze the candidate's profile against the job description and generate highly targeted interview questions.
        The questions should probe their weaknesses, verify their strengths, and uncover their actual depth of knowledge.
        You must return a JSON object with exactly these keys:
        - "score": A float from 0.0 to 10.0 indicating how challenging it will be to interview this candidate (10 = very straightforward, 0 = highly complex/risky).
        - "confidence": A float from 0.0 to 1.0 indicating your confidence in the score.
        - "explanation": A detailed explanation of the interview strategy.
        - "evidence": A list of strings showing the specific claims on their resume you want to test.
        - "recommendations": A list of 3 to 5 specific, behavioral, or technical interview questions.
        """
