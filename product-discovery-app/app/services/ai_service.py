import json
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from app.config import settings


class AIService:
    """AI service for generating requirements, SRS, wireframes, flows, and prototypes."""
    
    def __init__(self):
        self.provider = settings.AI_PROVIDER
        self.model = settings.AI_MODEL
        
        if self.provider == "openai":
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    async def _generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate content using the configured AI provider."""
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=4096
            )
            return response.choices[0].message.content
        else:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            return response.content[0].text
    
    async def generate_requirement_questions(
        self,
        project_name: str,
        product_type: str,
        target_users: str,
        description: str,
        category: str,
        existing_keys: List[str]
    ) -> List[Dict[str, Any]]:
        """Generate AI-powered questions for requirement gathering."""
        
        system_prompt = """You are an expert product discovery consultant. Generate targeted questions 
        to gather requirements for a software project. Each question should help understand specific 
        aspects of the product.
        
        Return a JSON array of questions with this structure:
        [
            {
                "question_key": "unique_key_snake_case",
                "question_text": "The question to ask",
                "question_type": "text|multiple_choice|checkbox",
                "options": ["option1", "option2"] // only for multiple_choice/checkbox
            }
        ]
        
        Generate 5-8 relevant questions based on the category."""
        
        category_focus = {
            "general": "core product vision, goals, and success metrics",
            "functional": "specific features, functionality, and user actions",
            "non_functional": "performance, security, scalability, and reliability requirements",
            "user_stories": "user personas, journeys, and use cases",
            "constraints": "budget, timeline, technical, and regulatory constraints",
            "technical": "technology preferences, integrations, and infrastructure"
        }
        
        user_prompt = f"""Project: {project_name}
Product Type: {product_type}
Target Users: {target_users}
Description: {description}

Category: {category}
Focus on: {category_focus.get(category, "general project requirements")}

Existing question keys to avoid: {existing_keys}

Generate questions that are specific, actionable, and will help build a comprehensive SRS document."""
        
        try:
            response = await self._generate(system_prompt, user_prompt)
            # Parse JSON from response
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                questions = json.loads(response[json_start:json_end])
                return questions
        except Exception as e:
            print(f"AI generation error: {e}")
        
        # Fallback questions if AI fails
        return self._get_fallback_questions(category)
    
    def _get_fallback_questions(self, category: str) -> List[Dict[str, Any]]:
        """Return fallback questions if AI fails."""
        fallback = {
            "general": [
                {"question_key": "project_goal", "question_text": "What is the main goal of this project?", "question_type": "text"},
                {"question_key": "success_metrics", "question_text": "How will you measure success?", "question_type": "text"},
                {"question_key": "timeline", "question_text": "What is your expected timeline?", "question_type": "multiple_choice", "options": ["1-3 months", "3-6 months", "6-12 months", "12+ months"]},
            ],
            "functional": [
                {"question_key": "core_features", "question_text": "What are the core features you need?", "question_type": "text"},
                {"question_key": "user_auth", "question_text": "Do you need user authentication?", "question_type": "multiple_choice", "options": ["Yes, email/password", "Yes, social login", "Yes, SSO", "No authentication needed"]},
                {"question_key": "data_types", "question_text": "What types of data will users work with?", "question_type": "text"},
            ],
            "non_functional": [
                {"question_key": "expected_users", "question_text": "How many concurrent users do you expect?", "question_type": "multiple_choice", "options": ["<100", "100-1000", "1000-10000", "10000+"]},
                {"question_key": "availability", "question_text": "What availability level is required?", "question_type": "multiple_choice", "options": ["Standard (99%)", "High (99.9%)", "Very High (99.99%)"]},
                {"question_key": "security_requirements", "question_text": "What security requirements do you have?", "question_type": "text"},
            ],
            "user_stories": [
                {"question_key": "primary_persona", "question_text": "Describe your primary user persona", "question_type": "text"},
                {"question_key": "user_journey", "question_text": "What is the main user journey?", "question_type": "text"},
                {"question_key": "pain_points", "question_text": "What pain points does this solve?", "question_type": "text"},
            ],
            "constraints": [
                {"question_key": "budget_range", "question_text": "What is your budget range?", "question_type": "multiple_choice", "options": ["<$10k", "$10k-$50k", "$50k-$100k", "$100k+"]},
                {"question_key": "tech_constraints", "question_text": "Are there any technology constraints?", "question_type": "text"},
                {"question_key": "regulatory", "question_text": "Any regulatory requirements (GDPR, HIPAA, etc.)?", "question_type": "text"},
            ],
            "technical": [
                {"question_key": "preferred_tech", "question_text": "Do you have preferred technologies?", "question_type": "text"},
                {"question_key": "integrations", "question_text": "What systems need to be integrated?", "question_type": "text"},
                {"question_key": "hosting_preference", "question_text": "What is your hosting preference?", "question_type": "multiple_choice", "options": ["Cloud (AWS/GCP/Azure)", "On-premise", "Hybrid", "No preference"]},
            ],
        }
        return fallback.get(category, fallback["general"])
    
    async def generate_srs(
        self,
        project_name: str,
        product_type: str,
        target_users: str,
        description: str,
        requirements: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate a comprehensive SRS document."""
        
        system_prompt = """You are an expert technical writer specializing in Software Requirements Specifications.
        Generate a comprehensive SRS document based on the provided requirements.
        
        Return a JSON object with this structure:
        {
            "content": {
                "introduction": {
                    "purpose": "...",
                    "scope": "...",
                    "definitions": [...],
                    "overview": "..."
                },
                "functional_requirements": [
                    {"id": "FR-001", "title": "...", "description": "...", "priority": "High|Medium|Low"}
                ],
                "non_functional_requirements": [
                    {"id": "NFR-001", "title": "...", "description": "...", "category": "Performance|Security|..."}
                ],
                "user_stories": [
                    {"id": "US-001", "as_a": "...", "i_want": "...", "so_that": "...", "acceptance_criteria": [...]}
                ],
                "acceptance_criteria": [...],
                "constraints": [...],
                "assumptions": [...]
            },
            "raw_text": "Full SRS document in markdown format"
        }"""
        
        req_text = "\n".join([
            f"- {r['category']}: {r['question']} → {r['answer']}"
            for r in requirements
        ])
        
        user_prompt = f"""Generate a complete SRS document for:

Project: {project_name}
Product Type: {product_type}
Target Users: {target_users}
Description: {description}

Gathered Requirements:
{req_text}

Create a professional, comprehensive SRS that covers all aspects of the project."""
        
        try:
            response = await self._generate(system_prompt, user_prompt)
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except Exception as e:
            print(f"SRS generation error: {e}")
        
        # Fallback SRS structure
        return {
            "content": {
                "introduction": {
                    "purpose": f"This document specifies requirements for {project_name}",
                    "scope": description or f"A {product_type} for {target_users}",
                    "definitions": [],
                    "overview": "This SRS outlines all functional and non-functional requirements."
                },
                "functional_requirements": [
                    {"id": "FR-001", "title": "Core Functionality", "description": "To be defined based on requirements", "priority": "High"}
                ],
                "non_functional_requirements": [
                    {"id": "NFR-001", "title": "Performance", "description": "System should be responsive", "category": "Performance"}
                ],
                "user_stories": [],
                "acceptance_criteria": [],
                "constraints": [],
                "assumptions": []
            },
            "raw_text": f"# SRS - {project_name}\n\nGenerated document placeholder."
        }
    
    async def generate_wireframes(
        self,
        project_name: str,
        product_type: str,
        target_users: str,
        srs_content: Optional[Dict] = None,
        requirements: Optional[List[Dict]] = None,
        screens: Optional[List[str]] = None,
        style: str = "modern"
    ) -> List[Dict[str, Any]]:
        """Generate wireframe data for screens."""
        
        system_prompt = """You are a UI/UX designer creating wireframe layouts.
        Generate wireframe data for each screen with elements positioned on a canvas.
        
        Return a JSON array of screens:
        [
            {
                "screen_name": "Screen Name",
                "description": "What this screen does",
                "layout": {
                    "width": 375,
                    "height": 812,
                    "elements": [
                        {"id": "el1", "type": "header", "label": "App Name", "x": 0, "y": 0, "width": 375, "height": 60},
                        {"id": "el2", "type": "button", "label": "Click Me", "x": 100, "y": 400, "width": 175, "height": 44}
                    ]
                }
            }
        ]
        
        Element types: header, nav, button, input, text, image, card, list, footer, icon, divider
        Use mobile dimensions (375x812) for mobile apps, larger for web."""
        
        context = f"Project: {project_name}, Type: {product_type}, Users: {target_users}"
        if srs_content:
            context += f"\nSRS Features: {json.dumps(srs_content.get('functional_requirements', [])[:5])}"
        
        screens_hint = f"Generate screens for: {screens}" if screens else "Determine appropriate screens based on the project"
        
        user_prompt = f"""{context}
Style: {style}
{screens_hint}

Generate 4-6 key screens with complete wireframe layouts."""
        
        try:
            response = await self._generate(system_prompt, user_prompt)
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except Exception as e:
            print(f"Wireframe generation error: {e}")
        
        # Fallback wireframes
        return self._get_fallback_wireframes(product_type)
    
    def _get_fallback_wireframes(self, product_type: str) -> List[Dict[str, Any]]:
        """Return fallback wireframes."""
        is_mobile = product_type == "mobile_app"
        width = 375 if is_mobile else 1200
        height = 812 if is_mobile else 800
        
        return [
            {
                "screen_name": "Home",
                "description": "Main landing/home screen",
                "layout": {
                    "width": width,
                    "height": height,
                    "elements": [
                        {"id": "header", "type": "header", "label": "App Name", "x": 0, "y": 0, "width": width, "height": 60},
                        {"id": "hero", "type": "text", "label": "Welcome Message", "x": 20, "y": 80, "width": width - 40, "height": 100},
                        {"id": "cta", "type": "button", "label": "Get Started", "x": (width - 200) // 2, "y": 200, "width": 200, "height": 50},
                    ]
                }
            },
            {
                "screen_name": "Login",
                "description": "User login screen",
                "layout": {
                    "width": width,
                    "height": height,
                    "elements": [
                        {"id": "header", "type": "header", "label": "Login", "x": 0, "y": 0, "width": width, "height": 60},
                        {"id": "email", "type": "input", "label": "Email", "x": 20, "y": 120, "width": width - 40, "height": 50},
                        {"id": "password", "type": "input", "label": "Password", "x": 20, "y": 190, "width": width - 40, "height": 50},
                        {"id": "submit", "type": "button", "label": "Sign In", "x": 20, "y": 270, "width": width - 40, "height": 50},
                    ]
                }
            },
            {
                "screen_name": "Dashboard",
                "description": "Main dashboard after login",
                "layout": {
                    "width": width,
                    "height": height,
                    "elements": [
                        {"id": "header", "type": "header", "label": "Dashboard", "x": 0, "y": 0, "width": width, "height": 60},
                        {"id": "card1", "type": "card", "label": "Stats Card 1", "x": 20, "y": 80, "width": (width - 60) // 2, "height": 120},
                        {"id": "card2", "type": "card", "label": "Stats Card 2", "x": (width + 20) // 2, "y": 80, "width": (width - 60) // 2, "height": 120},
                        {"id": "list", "type": "list", "label": "Recent Items", "x": 20, "y": 220, "width": width - 40, "height": 300},
                    ]
                }
            },
        ]
    
    async def generate_user_flows(
        self,
        project_name: str,
        product_type: str,
        wireframes: List[Dict[str, Any]],
        srs_content: Optional[Dict] = None,
        flow_type: str = "main"
    ) -> List[Dict[str, Any]]:
        """Generate user flow diagrams."""
        
        system_prompt = """You are a UX designer creating user flow diagrams.
        Generate flow data with nodes (screens/actions) and edges (connections).
        
        Return a JSON array:
        [
            {
                "flow_name": "Main User Flow",
                "description": "Primary user journey",
                "flow": {
                    "nodes": [
                        {"id": "n1", "type": "start", "label": "Start", "x": 100, "y": 50},
                        {"id": "n2", "type": "screen", "label": "Home", "x": 100, "y": 150},
                        {"id": "n3", "type": "decision", "label": "Logged in?", "x": 100, "y": 250},
                        {"id": "n4", "type": "screen", "label": "Login", "x": 250, "y": 250},
                        {"id": "n5", "type": "screen", "label": "Dashboard", "x": 100, "y": 350},
                        {"id": "n6", "type": "end", "label": "End", "x": 100, "y": 450}
                    ],
                    "edges": [
                        {"id": "e1", "source": "n1", "target": "n2", "label": ""},
                        {"id": "e2", "source": "n2", "target": "n3", "label": ""},
                        {"id": "e3", "source": "n3", "target": "n4", "label": "No"},
                        {"id": "e4", "source": "n3", "target": "n5", "label": "Yes"},
                        {"id": "e5", "source": "n4", "target": "n5", "label": "Success"},
                        {"id": "e6", "source": "n5", "target": "n6", "label": ""}
                    ]
                }
            }
        ]
        
        Node types: start, end, screen, decision, action"""
        
        screen_names = [w.get("name", "Screen") for w in wireframes]
        
        user_prompt = f"""Project: {project_name}
Type: {product_type}
Flow Type: {flow_type}
Available Screens: {screen_names}

Generate user flows showing how users navigate between screens."""
        
        try:
            response = await self._generate(system_prompt, user_prompt)
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except Exception as e:
            print(f"User flow generation error: {e}")
        
        # Fallback flow
        return [{
            "flow_name": "Main User Flow",
            "description": "Primary navigation flow",
            "flow": {
                "nodes": [
                    {"id": "start", "type": "start", "label": "Start", "x": 100, "y": 50},
                    {"id": "home", "type": "screen", "label": "Home", "x": 100, "y": 150},
                    {"id": "end", "type": "end", "label": "End", "x": 100, "y": 250},
                ],
                "edges": [
                    {"id": "e1", "source": "start", "target": "home", "label": ""},
                    {"id": "e2", "source": "home", "target": "end", "label": ""},
                ]
            }
        }]
    
    async def generate_prototype(
        self,
        project_name: str,
        wireframes: List[Dict[str, Any]],
        flows: List[Dict[str, Any]],
        include_animations: bool = True,
        theme: str = "light"
    ) -> Dict[str, Any]:
        """Generate interactive prototype data."""
        
        # Build prototype from wireframes and flows
        screens = []
        for wf in wireframes:
            screen = {
                "id": f"screen_{wf['id']}",
                "name": wf["name"],
                "elements": wf["data"].get("elements", []),
                "interactions": []
            }
            
            # Add interactions based on element types
            for elem in screen["elements"]:
                if elem.get("type") == "button":
                    screen["interactions"].append({
                        "element_id": elem["id"],
                        "trigger": "click",
                        "action": "navigate",
                        "target": None  # Will be linked based on flows
                    })
            
            screens.append(screen)
        
        # Link interactions based on flows
        for flow in flows:
            flow_data = flow if isinstance(flow, dict) else {}
            edges = flow_data.get("edges", [])
            for edge in edges:
                source_id = edge.get("source", "")
                target_id = edge.get("target", "")
                # Match screens and update interactions
                for screen in screens:
                    if source_id in screen["id"] or source_id in screen["name"].lower():
                        for interaction in screen["interactions"]:
                            if interaction["target"] is None:
                                # Find target screen
                                for target_screen in screens:
                                    if target_id in target_screen["id"] or target_id in target_screen["name"].lower():
                                        interaction["target"] = target_screen["id"]
                                        break
        
        return {
            "screens": screens,
            "start_screen": screens[0]["id"] if screens else None,
            "theme": {
                "mode": theme,
                "primary_color": "#6366f1" if theme == "light" else "#818cf8",
                "background": "#ffffff" if theme == "light" else "#1f2937",
                "text": "#111827" if theme == "light" else "#f9fafb"
            },
            "settings": {
                "animations": include_animations,
                "transition_duration": 300
            }
        }
    
    async def get_suggestions(
        self,
        project_name: str,
        product_type: str,
        requirements: List[Dict[str, Any]],
        srs_content: Optional[Dict] = None,
        wireframes: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Get AI suggestions for improving the project."""
        
        system_prompt = """You are a product consultant reviewing a project.
        Analyze the provided information and suggest improvements.
        
        Return JSON:
        {
            "suggestions": [
                {"type": "improvement|missing|warning", "category": "requirements|design|ux", "message": "...", "priority": "high|medium|low"}
            ],
            "quality_score": 0.0-1.0
        }"""
        
        answered = sum(1 for r in requirements if r.get("answer"))
        total = len(requirements)
        
        context = f"""Project: {project_name}
Type: {product_type}
Requirements answered: {answered}/{total}
Has SRS: {srs_content is not None}
Wireframes count: {len(wireframes) if wireframes else 0}"""
        
        user_prompt = f"""{context}

Analyze this project and provide actionable suggestions for improvement."""
        
        try:
            response = await self._generate(system_prompt, user_prompt)
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except Exception as e:
            print(f"Suggestions generation error: {e}")
        
        # Fallback suggestions
        suggestions = []
        quality = 0.5
        
        if answered < total:
            suggestions.append({
                "type": "warning",
                "category": "requirements",
                "message": f"Complete all requirements ({answered}/{total} answered)",
                "priority": "high"
            })
            quality -= 0.2
        
        if not srs_content:
            suggestions.append({
                "type": "missing",
                "category": "requirements",
                "message": "Generate SRS document to formalize requirements",
                "priority": "high"
            })
            quality -= 0.1
        
        if not wireframes:
            suggestions.append({
                "type": "missing",
                "category": "design",
                "message": "Generate wireframes to visualize the product",
                "priority": "medium"
            })
        
        return {"suggestions": suggestions, "quality_score": max(0, quality)}

