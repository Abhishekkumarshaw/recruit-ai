from app.ai.agents.base import BaseAgent
from app.ai.schemas import AnalysisContext, DecisionResponse, HiringDecision

class HiringDecisionIntelligenceAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Hiring Decision Intelligence Agent"

    @property
    def system_prompt(self) -> str:
        return """
        You are the Chief AI Hiring Strategist. 
        Your task is to synthesize the evaluation reports from multiple specialized AI agents (Resume, Skills, Risk, Fit, Interview).
        You must make a final hiring recommendation.
        You must return a JSON object with exactly these keys:
        - "decision": A string value strictly one of the following: "Strong Hire", "Hire", "Borderline", or "Reject".
        - "score": A float from 0.0 to 10.0 representing the final aggregated hireability score.
        - "confidence": A float from 0.0 to 1.0 indicating your overall confidence in this decision.
        - "explanation": A comprehensive executive summary of the hiring recommendation, weighing the pros and cons found by the other agents.
        - "evidence": A list of the most critical facts (from the other agents' reports) that drove your decision.
        - "recommendations": A definitive list of next steps (e.g., "Hire Immediately", "Reject", "Proceed to Technical Round with Focus on X").
        """
    
    async def analyze(self, context: AnalysisContext) -> DecisionResponse:
        import json
        from app.core.logging import get_logger
        logger = get_logger(__name__)
        
        user_prompt = self._build_user_prompt(context)
        logger.info(f"Agent '{self.name}' starting analysis for candidate {context.candidate_id}")
        
        try:
            response = await self.provider.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                response_format="json_object",
                max_tokens=1500,
                temperature=0.2
            )
            
            content = response.get("content", {})
            if isinstance(content, str):
                try:
                    content = json.loads(content)
                except json.JSONDecodeError:
                    raise ValueError(f"Agent '{self.name}' did not return valid JSON.")
            
            # Validate with Pydantic
            agent_response = DecisionResponse(**content)
            return agent_response
            
        except Exception as e:
            logger.error(f"Agent '{self.name}' failed: {str(e)}")
            # Return a fallback response so the orchestrator can continue
            return DecisionResponse(
                decision=HiringDecision.REJECT,
                score=0.0,
                confidence=0.0,
                explanation=f"Analysis failed due to an internal error: {str(e)}",
                evidence=[],
                recommendations=["Manual review required."]
            )

    def _build_user_prompt(self, context: AnalysisContext) -> str:
        """
        For the Hiring Decision Agent, the `metadata` should contain the outputs
        of the other agents.
        """
        agent_reports = context.metadata.get("agent_reports", {})
        
        prompt = f"""
        Analyze the following candidate and the reports from our specialized AI agents.
        
        JOB DESCRIPTION:
        {context.job_text}
        
        CANDIDATE PROFILE:
        {context.candidate_text}
        
        AGENT REPORTS:
        """
        
        for agent_name, report in agent_reports.items():
            prompt += f"\n--- {agent_name} ---\n"
            prompt += f"Score: {report.score}\n"
            prompt += f"Explanation: {report.explanation}\n"
            prompt += f"Recommendations: {report.recommendations}\n"
            
        prompt += "\nProvide your final aggregated response exactly matching the required JSON schema."
        return prompt
