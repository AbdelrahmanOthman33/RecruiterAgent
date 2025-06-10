# Applicant Selection Feature

## Overview
This feature allows users to select applicants for chat conversations in two ways:
1. **Drag and Drop**: Drag applicants from the sidebar to the chat area
2. **@ Mentions**: Type `@` in the chat input to see a dropdown of applicants to mention

## Implementation Details

### Frontend Changes

#### 1. Updated Types (`frontend/src/types.ts`)
- Added `selectedApplicantIds?: string[]` to the `Message` interface to track which applicants are mentioned in each message

#### 2. Created ApplicantSelector Component (`frontend/src/features/chat/components/ApplicantSelector.tsx`)
- **Purpose**: Provides a collapsible sidebar showing all applicants
- **Features**:
  - Search functionality to filter applicants
  - Drag and drop support for each applicant
  - Click to select functionality
  - Visual feedback during dragging
  - Instructions for users

#### 3. Enhanced Chat Component (`frontend/src/features/chat/components/Chat.tsx`)
- **New State**:
  - `selectedApplicants`: Currently selected applicants for the message
  - `allApplicants`: All available applicants fetched from API
  - `showMentionSuggestions`: Controls @ mention dropdown visibility
  - `mentionQuery`: Current search query for @ mentions
  - `isApplicantSelectorOpen`: Controls applicant sidebar visibility

- **New Features**:
  - **Applicant Loading**: Fetches all applicants on component mount
  - **Drag & Drop Support**: 
    - `handleDrop()`: Processes dropped applicant data
    - `handleDragOver()`: Allows drop operations
  - **@ Mention System**:
    - `handleMessageChange()`: Detects @ symbols and shows suggestions
    - `insertMention()`: Inserts selected applicant name into message
    - `filteredApplicants`: Shows matching applicants based on query
  - **Selected Applicants Display**: Shows chips of selected applicants
  - **Message Enhancement**: Sends applicant IDs along with message content
  - **Visual Indicators**: Shows mentioned applicants in chat bubbles

### Backend Changes

#### 1. Enhanced WebSocket Handler (`backend/main.py`)
- **New Parameter**: `applicant_ids` extracted from incoming messages
- **Applicant Context**: When applicant IDs are provided:
  - Fetches full applicant data from database
  - Creates detailed context with applicant information
  - Includes name, email, phone, and resume summary
  - Appends this context to the user message before sending to LLM

#### 2. Enhanced Message Processing
```python
# If applicant_ids are provided, fetch applicant data and add context
applicant_context = ""
if applicant_ids:
    with get_db() as db:
        applicants = []
        for applicant_id in applicant_ids:
            applicant = get_applicant(db, applicant_id)
            if applicant:
                applicants.append(applicant)
        
        if applicants:
            applicant_context = "\n\nThe following applicants are being discussed in this message:\n"
            for applicant in applicants:
                applicant_context += f"\n**{applicant.first_name} {applicant.last_name}** (ID: {applicant.applicant_id})\n"
                applicant_context += f"Email: {applicant.email}\n"
                if applicant.phone_number:
                    applicant_context += f"Phone: {applicant.phone_number}\n"
                applicant_context += f"Resume Summary:\n{applicant.resume_markdown[:500]}...\n"
                applicant_context += "---\n"

# Combine the user message with applicant context
enhanced_message = user_message + applicant_context
```

## User Experience

### How to Use the Feature

1. **Open Chat**: Navigate to any chat in the application
2. **View Applicants**: Click the expand button on the right sidebar to see all applicants
3. **Select Applicants**: 
   - **Method 1**: Drag an applicant from the sidebar and drop it into the chat area
   - **Method 2**: Type `@` in the message input and select from the dropdown
4. **Send Message**: Selected applicants will be shown as chips above the input. Send your message normally
5. **LLM Context**: The AI will receive detailed information about the selected applicants along with your message

### Visual Feedback

- **Selected Applicants**: Shown as blue chips above the message input
- **Drag Operations**: Applicants become semi-transparent when being dragged
- **@ Mentions**: Dropdown appears with matching applicants when typing `@`
- **Chat History**: User messages show mentioned applicants as outlined chips
- **Remove Selection**: Click the X on any chip to remove an applicant from selection

## Technical Benefits

1. **Rich Context**: LLM receives comprehensive applicant information automatically
2. **User Friendly**: Intuitive drag-and-drop and mention interfaces
3. **Persistent History**: Message history shows which applicants were discussed
4. **Search Functionality**: Easy to find specific applicants in large lists
5. **Type Safety**: Full TypeScript support with proper interfaces

## API Changes

### WebSocket Message Format
```json
{
  "message": "What do you think about this candidate?",
  "job_description": "Senior Software Engineer...",
  "chat_id": "chat_123",
  "job_id": "job_456",
  "applicant_ids": ["applicant_789", "applicant_012"]
}
```

### Enhanced LLM Input
The LLM receives messages in this format:
```
User message: "What do you think about this candidate?"

The following applicants are being discussed in this message:

**John Doe** (ID: applicant_789)
Email: john.doe@example.com
Phone: +1-555-0123
Resume Summary: Experienced software engineer with 5 years...
---

**Jane Smith** (ID: applicant_012)
Email: jane.smith@example.com
Resume Summary: Full-stack developer with expertise in React...
---
```

This provides the LLM with comprehensive context about the applicants being discussed, enabling more informed and relevant responses. 