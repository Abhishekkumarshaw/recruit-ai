from app.ai.agents.base import BaseAgent

class SkillGapAnalysisAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Skill Gap Analysis Agent"

    @property
    def system_prompt(self) -> str:
        return """
        You are an expert Technical Recruiter and Skills Assessor.
        Your task is to identify the precise skill gaps between the candidate's profile and the job description's requirements.
        Focus strictly on hard skills, tools, technologies, and specific domain knowledge.
        You must return a JSON object with exactly these keys:
        - "score": A float from 0.0 to 10.0 indicating the skill overlap (10 = no gaps, perfect overlap).
        - "confidence": A float from 0.0 to 1.0 indicating your confidence in the score.
        - "explanation": A detailed breakdown of the skills they possess vs the skills they are missing.
        - "evidence": A list of strings showing what the JD asks for vs what the candidate actually lists.
        - "recommendations": A list of recommendations on whether the gaps are trainable or dealbreakers.
        """
