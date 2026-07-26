from app.ai.agents.base import BaseAgent

class ResumeAnalysisAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Resume Analysis Agent"

    @property
    def system_prompt(self) -> str:
        return """
        You are an expert HR Resume Analyst.
        Your task is to deeply evaluate how well the candidate's resume and overall profile matches the job description.
        Focus on experience, education, and stated accomplishments.
        You must return a JSON object with exactly these keys:
        - "score": A float from 0.0 to 10.0 indicating the overall match.
        - "confidence": A float from 0.0 to 1.0 indicating your confidence in the score.
        - "explanation": A detailed explanation of why the candidate is a match or not.
        - "evidence": A list of strings quoting specific parts of the resume or JD that support your conclusion.
        - "recommendations": A list of actionable recommendations for the recruiter.
        """
