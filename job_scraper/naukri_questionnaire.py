"""
Questionnaire Learning System for Naukri.com
Learns and stores answers to application questions
"""
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
import re

logger = logging.getLogger(__name__)


class QuestionnaireManager:
    """Manages questionnaire answers with learning capabilities"""

    def __init__(self, db_file_path):
        self.db_file = Path(db_file_path)
        self.answers = {}
        self.load_answers()

    def load_answers(self):
        """Load saved questionnaire answers from JSON file"""
        try:
            if self.db_file.exists():
                with open(self.db_file, 'r') as f:
                    self.answers = json.load(f)
                logger.info(f"Loaded {len(self.answers)} learned question patterns")
            else:
                logger.info("No existing questionnaire database found, starting fresh")
                self.answers = {}
        except Exception as e:
            logger.error(f"Error loading questionnaire database: {e}", exc_info=True)
            self.answers = {}

    def save_answers(self):
        """Save questionnaire answers to JSON file"""
        try:
            # Create directory if it doesn't exist
            self.db_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.db_file, 'w') as f:
                json.dump(self.answers, f, indent=2)
            logger.info(f"Saved {len(self.answers)} question patterns to database")
        except Exception as e:
            logger.error(f"Error saving questionnaire database: {e}", exc_info=True)

    def normalize_question(self, question_text):
        """Normalize question text for matching"""
        # Convert to lowercase
        normalized = question_text.lower().strip()

        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)

        # Remove special characters but keep alphanumeric and common punctuation
        normalized = re.sub(r'[^\w\s?.,()-]', '', normalized)

        return normalized

    def extract_question_pattern(self, question_text):
        """Extract key pattern from question for matching similar questions"""
        normalized = self.normalize_question(question_text)

        # Extract key phrases
        patterns = []

        # Common question patterns
        if "willing to relocate" in normalized or "relocate" in normalized:
            patterns.append("willing_to_relocate")

        if "notice period" in normalized:
            patterns.append("notice_period")

        if "current ctc" in normalized or "current salary" in normalized:
            patterns.append("current_ctc")

        if "expected ctc" in normalized or "expected salary" in normalized:
            patterns.append("expected_ctc")

        if "years of experience" in normalized or "experience in" in normalized:
            # Extract skill name
            skill_match = re.search(r'experience (?:in|with) ([\w\s]+)', normalized)
            if skill_match:
                skill = skill_match.group(1).strip().replace(' ', '_')
                patterns.append(f"experience_{skill}")
            else:
                patterns.append("years_of_experience")

        if "have" in normalized and "laptop" in normalized:
            patterns.append("have_laptop")

        if "night shift" in normalized or "rotational shift" in normalized:
            patterns.append("willing_night_shift")

        if "why should we hire you" in normalized or "why hire you" in normalized:
            patterns.append("why_hire_you")

        if "cover letter" in normalized:
            patterns.append("cover_letter")

        if "current location" in normalized or "present location" in normalized:
            patterns.append("current_location")

        if "current company" in normalized or "present employer" in normalized:
            patterns.append("current_company")

        if "total experience" in normalized:
            patterns.append("total_experience")

        # If no specific pattern found, use the full normalized text as pattern
        if not patterns:
            patterns.append(normalized)

        return patterns

    def find_answer(self, question_text, question_type="text"):
        """Find answer for a question based on learned patterns"""
        patterns = self.extract_question_pattern(question_text)

        for pattern in patterns:
            if pattern in self.answers:
                answer_data = self.answers[pattern]
                logger.debug(f"Found answer for pattern '{pattern}': {answer_data.get('answer', '')[:50]}...")
                return answer_data.get('answer')

        logger.debug(f"No learned answer found for question: {question_text[:50]}...")
        return None

    def learn_answer(self, question_text, answer, question_type="text", field_label=None):
        """Learn and store answer for a question"""
        patterns = self.extract_question_pattern(question_text)

        # Store under all matching patterns
        for pattern in patterns:
            self.answers[pattern] = {
                "question_text": question_text,
                "answer": answer,
                "type": question_type,
                "field_label": field_label,
                "count": self.answers.get(pattern, {}).get("count", 0) + 1
            }

        logger.info(f"Learned answer for pattern(s): {', '.join(patterns)}")
        self.save_answers()

    def get_suggested_answer(self, question_text, question_type, config):
        """Get suggested answer from config defaults or learned answers"""
        # First try to find learned answer
        learned_answer = self.find_answer(question_text, question_type)
        if learned_answer:
            return learned_answer

        # Fall back to config defaults
        if hasattr(config, 'DEFAULT_ANSWERS'):
            patterns = self.extract_question_pattern(question_text)
            for pattern in patterns:
                if pattern in config.DEFAULT_ANSWERS:
                    return config.DEFAULT_ANSWERS[pattern]

        # Fall back to personal info if applicable
        if hasattr(config, 'PERSONAL_INFO'):
            if "current location" in question_text.lower():
                return config.PERSONAL_INFO.get('current_location', '')
            if "current company" in question_text.lower():
                return config.PERSONAL_INFO.get('current_company', '')
            if "phone" in question_text.lower() or "mobile" in question_text.lower():
                return config.PERSONAL_INFO.get('phone', '')

        return None

    def get_all_patterns(self):
        """Get all learned question patterns"""
        return list(self.answers.keys())

    def get_statistics(self):
        """Get statistics about learned questions"""
        stats = {
            'total_patterns': len(self.answers),
            'by_type': {},
            'most_common': []
        }

        # Count by type
        for pattern, data in self.answers.items():
            q_type = data.get('type', 'text')
            stats['by_type'][q_type] = stats['by_type'].get(q_type, 0) + 1

        # Get most common questions
        sorted_patterns = sorted(
            self.answers.items(),
            key=lambda x: x[1].get('count', 0),
            reverse=True
        )
        stats['most_common'] = [
            {
                'pattern': pattern,
                'count': data.get('count', 0),
                'question': data.get('question_text', '')[:80]
            }
            for pattern, data in sorted_patterns[:10]
        ]

        return stats

    def export_answers(self, export_path):
        """Export answers to a human-readable file"""
        try:
            with open(export_path, 'w') as f:
                f.write("Naukri Questionnaire Learned Answers\n")
                f.write("=" * 80 + "\n\n")

                for pattern, data in sorted(self.answers.items()):
                    f.write(f"Pattern: {pattern}\n")
                    f.write(f"Question: {data.get('question_text', 'N/A')}\n")
                    f.write(f"Type: {data.get('type', 'text')}\n")
                    f.write(f"Answer: {data.get('answer', 'N/A')}\n")
                    f.write(f"Times seen: {data.get('count', 0)}\n")
                    f.write("-" * 80 + "\n\n")

            logger.info(f"Exported answers to {export_path}")
        except Exception as e:
            logger.error(f"Error exporting answers: {e}", exc_info=True)

    def import_answers(self, import_path):
        """Import answers from another questionnaire database"""
        try:
            with open(import_path, 'r') as f:
                imported_data = json.load(f)

            # Merge with existing answers
            for pattern, data in imported_data.items():
                if pattern in self.answers:
                    # Update count
                    self.answers[pattern]['count'] = (
                        self.answers[pattern].get('count', 0) + data.get('count', 0)
                    )
                else:
                    self.answers[pattern] = data

            self.save_answers()
            logger.info(f"Imported {len(imported_data)} patterns from {import_path}")
        except Exception as e:
            logger.error(f"Error importing answers: {e}", exc_info=True)

    def clear_all_answers(self):
        """Clear all learned answers (use with caution)"""
        logger.warning("Clearing all learned questionnaire answers")
        self.answers = {}
        self.save_answers()
