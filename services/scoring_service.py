from typing import List, Dict, Any
from models.request import ScoringRequest
from models.response import JobScore, ScoringResponse
from services.llm_service import LLMService
from config.settings import settings
import asyncio
import json

class ScoringService:
    def __init__(self):
        self.llm_service = LLMService()
    
    def _build_user_prompt(
        self,
        job: Dict[str, Any],
        scoring_prompt: str,
        positive_examples: List[str],
        negative_examples: List[str]
    ) -> str:
        """Build the user prompt for scoring a single job"""
        
        prompt_parts = [
            f"## Job to Score\n{json.dumps(job, indent=2)}\n",
            f"## Scoring Criteria\n{scoring_prompt}\n"
        ]
        
        if positive_examples:
            prompt_parts.append(
                f"## Positive Examples (Good Matches)\n" + 
                "\n".join(f"- {ex}" for ex in positive_examples) + "\n"
            )
        
        if negative_examples:
            prompt_parts.append(
                f"## Negative Examples (Poor Matches)\n" + 
                "\n".join(f"- {ex}" for ex in negative_examples) + "\n"
            )
        
        prompt_parts.append(
            "Based on the criteria and examples provided, score this job's vibe match from 1-10 "
            "(with 0.1 precision) and provide clear reasoning for your score."
        )
        
        return "\n".join(prompt_parts)
    
    async def score_single_job(
        self,
        job: Dict[str, Any],
        system_prompt: str,
        scoring_prompt: str,
        positive_examples: List[str],
        negative_examples: List[str]
    ) -> JobScore:
        """Score a single job"""
        
        user_prompt = self._build_user_prompt(
            job, scoring_prompt, positive_examples, negative_examples
        )
        
        result = await self.llm_service.call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            trace_name=f"score_job_{job['id']}",
            metadata={"job_id": job['id']}
        )
        
        return JobScore(
            job_id=job['id'],
            vibe_score=result['vibe_score'],
            reasoning=result['reasoning']
        )
    
    async def score_jobs(self, request: ScoringRequest) -> ScoringResponse:
        """Score all jobs in the request"""
        
        # Get system prompt from Langfuse
        system_prompt = self.llm_service.get_system_prompt(
            settings.scoring_system_prompt_id
        )
        
        # Score all jobs concurrently (with some limit)
        semaphore = asyncio.Semaphore(5)  # Limit concurrent calls
        
        async def score_with_limit(job):
            async with semaphore:
                return await self.score_single_job(
                    job=job,
                    system_prompt=system_prompt,
                    scoring_prompt=request.scoring_prompt,
                    positive_examples=request.positive_examples,
                    negative_examples=request.negative_examples
                )
        
        # Process all jobs
        tasks = [score_with_limit(job) for job in request.jobs]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out any errors and collect successful scores
        successful_scores = []
        for result in results:
            if isinstance(result, JobScore):
                successful_scores.append(result)
            else:
                # Log error but continue
                print(f"Error scoring job: {result}")
        
        return ScoringResponse(
            results=successful_scores,
            total_jobs_processed=len(successful_scores),
            prompt_version=settings.scoring_system_prompt_id
        )