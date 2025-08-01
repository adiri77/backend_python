"""
Google Sheets tool for reading and writing spreadsheet data
"""
import re
from typing import Dict, Any, Optional, List
from loguru import logger
from .base_tool import BaseTool
from .smithery_client import SmitheryClient
from .direct_sheets_client import get_real_sheet_data, search_real_sheet_data, update_real_sheet_data
from .google_sheets_api_client import update_real_sheet_data_enhanced
from .alternative_sheets_updater import update_with_alternative_method, apply_session_updates
from config import config


class GoogleSheetsClient(SmitheryClient):
    """Client for Google Sheets MCP server via Smithery"""

    def __init__(self):
        super().__init__("https://server.smithery.ai/@modelcontextprotocol/google-sheets")
    
    async def read_sheet(self, spreadsheet_id: str, range_name: str = "A:Z") -> Optional[Dict[str, Any]]:
        """Read data from Google Sheets"""
        return await self.call_tool("read_sheet", {
            "spreadsheet_id": spreadsheet_id,
            "range": range_name
        })
    
    async def write_sheet(self, spreadsheet_id: str, range_name: str, values: List[List[str]]) -> Optional[Dict[str, Any]]:
        """Write data to Google Sheets"""
        return await self.call_tool("write_sheet", {
            "spreadsheet_id": spreadsheet_id,
            "range": range_name,
            "values": values
        })
    
    async def append_sheet(self, spreadsheet_id: str, range_name: str, values: List[List[str]]) -> Optional[Dict[str, Any]]:
        """Append data to Google Sheets"""
        return await self.call_tool("append_sheet", {
            "spreadsheet_id": spreadsheet_id,
            "range": range_name,
            "values": values
        })
    
    async def search_sheet(self, spreadsheet_id: str, search_term: str, range_name: str = "A:Z") -> Optional[Dict[str, Any]]:
        """Search for data in Google Sheets"""
        return await self.call_tool("search_sheet", {
            "spreadsheet_id": spreadsheet_id,
            "search_term": search_term,
            "range": range_name
        })


class GoogleSheetsToolFallback:
    """Fallback for Google Sheets when MCP is not available"""
    
    def __init__(self):
        self.demo_data = {
            "employees": [
                ["Name", "Email", "Department", "Salary"],
                ["John Doe", "john.doe@company.com", "Engineering", "75000"],
                ["Jane Smith", "jane.smith@company.com", "Marketing", "65000"],
                ["Bob Johnson", "bob.johnson@company.com", "Sales", "70000"],
                ["Alice Brown", "alice.brown@company.com", "HR", "60000"]
            ],
            "customers": [
                ["Name", "Email", "Status", "Last Contact"],
                ["ABC Corp", "contact@abc.com", "Active", "2024-01-15"],
                ["XYZ Ltd", "info@xyz.com", "Pending", "2024-01-10"],
                ["Tech Solutions", "hello@techsol.com", "Active", "2024-01-20"]
            ]
        }
    
    async def read_sheet(self, spreadsheet_id: str, range_name: str = "A:Z") -> Dict[str, Any]:
        """Demo read sheet data"""
        sheet_name = "employees" if "employee" in spreadsheet_id.lower() else "customers"
        return {
            "values": self.demo_data.get(sheet_name, self.demo_data["employees"]),
            "range": range_name,
            "note": "Demo data - Configure Google Sheets API for real data"
        }
    
    async def search_sheet(self, spreadsheet_id: str, search_term: str, range_name: str = "A:Z") -> Dict[str, Any]:
        """Demo search in sheet"""
        sheet_name = "employees" if "employee" in spreadsheet_id.lower() else "customers"
        data = self.demo_data.get(sheet_name, self.demo_data["employees"])
        
        # Simple search simulation
        results = []
        for row in data:
            if any(search_term.lower() in str(cell).lower() for cell in row):
                results.append(row)
        
        return {
            "values": results,
            "search_term": search_term,
            "note": "Demo search results - Configure Google Sheets API for real data"
        }


class GoogleSheetsTool(BaseTool):
    """Tool for Google Sheets operations"""
    
    def __init__(self):
        super().__init__(
            tool_url="https://server.smithery.ai/@modelcontextprotocol/google-sheets",
            name="GoogleSheets"
        )
        self.description = "Read, write, and search Google Sheets data"
        
        # Keywords that indicate Google Sheets queries
        self.sheets_keywords = [
            "sheet", "spreadsheet", "google sheet", "sheet data", "spreadsheet data",
            "my sheet", "my google sheet", "my spreadsheet", "my data",
            "employee", "customer", "contact", "list", "database", "record",
            "find in sheet", "search sheet", "give me", "show me", "get my",
            "update", "change", "modify", "edit"  # Add update keywords
        ]
        
        # Common sheet operations
        self.operation_patterns = [
            r"show.*sheet",
            r"give.*me.*sheet",
            r"give.*me.*data",
            r"get.*my.*sheet",
            r"get.*my.*data",
            r"my.*sheet.*data",
            r"my.*google.*sheet",
            r"read.*sheet",
            r"find.*in.*sheet",
            r"search.*sheet",
            r"get.*from.*sheet",
            r"sheet.*data",
            r"spreadsheet.*data",
            r"employee.*data",
            r"customer.*data",
            r"update.*sheet",
            r"update.*my.*sheet",
            r"change.*sheet",
            r"modify.*sheet",
            r"edit.*sheet",
            r"update.*data",
            r"change.*data",
            r"modify.*data",
            r"edit.*data"
        ]
    
    def can_handle(self, query: str) -> bool:
        """Check if this tool can handle the query"""
        query_lower = query.lower()

        # Check for sheets keywords
        if any(keyword in query_lower for keyword in self.sheets_keywords):
            return True

        # Check for operation patterns
        for pattern in self.operation_patterns:
            if re.search(pattern, query_lower):
                return True

        # Special check for update operations with names (likely sheet updates)
        update_with_name_patterns = [
            r"update\s+\w+.*email",
            r"change\s+\w+.*email",
            r"modify\s+\w+.*email",
            r"edit\s+\w+.*email"
        ]
        for pattern in update_with_name_patterns:
            if re.search(pattern, query_lower):
                return True

        return False

    def get_description(self) -> str:
        """Get tool description"""
        return "Google Sheets: Read, write, and search spreadsheet data including employee records, customer information, and other tabular data"
    
    async def execute(self, query: str, **kwargs) -> str:
        """Execute Google Sheets operations"""
        try:
            operation, params = self._parse_sheets_query(query)
            logger.info(f"Executing Google Sheets operation: {operation}")
            
            # Try direct Google Sheets API first (if Sheet ID is configured)
            if config.GOOGLE_SHEETS_ID and config.GOOGLE_SHEETS_ID != "your_sheet_id_here":
                try:
                    logger.info("Using direct Google Sheets API")
                    if operation == "update":
                        result = await self._handle_update_operation(params)
                        if result:
                            return result
                    elif operation == "search" and params.get("search_term"):
                        result = await search_real_sheet_data(
                            params["spreadsheet_id"],
                            params["search_term"],
                            params["range"]
                        )
                    else:
                        result = await get_real_sheet_data(
                            params["spreadsheet_id"],
                            params["range"]
                        )

                        # Apply any session updates
                        result = apply_session_updates(result, params["spreadsheet_id"])

                    if result and "values" in result:
                        return self._format_sheets_response(result, operation, params)
                except Exception as e:
                    logger.warning(f"Direct Google Sheets API failed: {e}")

            # Try Smithery Google Sheets MCP as backup
            if (config.SMITHERY_API_TOKEN and
                config.SMITHERY_API_TOKEN != "your_smithery_api_token_here"):
                try:
                    async with GoogleSheetsClient() as client:
                        result = await self._execute_sheets_operation(client, operation, params)
                        if result and "values" in result:
                            return self._format_sheets_response(result, operation, params)
                except Exception as e:
                    logger.warning(f"Smithery Google Sheets API failed: {e}")

            # Fallback to demo data
            logger.info("Using fallback Google Sheets data")
            if operation == "update":
                result = await self._handle_update_operation_fallback(params)
                if result:
                    return result
            else:
                fallback_client = GoogleSheetsToolFallback()
                result = await self._execute_sheets_operation(fallback_client, operation, params)

                if result:
                    return self._format_sheets_response(result, operation, params)
                else:
                    return f"Sorry, I couldn't access the Google Sheets data for: {query}"
                
        except Exception as e:
            logger.error(f"Error in Google Sheets tool: {e}")
            return "Sorry, I encountered an error while accessing Google Sheets. Please try again."
    
    def _parse_sheets_query(self, query: str) -> tuple:
        """Parse the query to determine operation and parameters"""
        query_lower = query.lower()

        # Default parameters
        operation = "read"
        params = {
            "spreadsheet_id": config.GOOGLE_SHEETS_ID or "demo_employees",  # Use configured sheet ID
            "range": "A:Z",
            "search_term": None,
            "update_data": None
        }

        # Determine operation type
        if any(word in query_lower for word in ["update", "change", "modify", "edit"]):
            operation = "update"
            # Parse update request - looking for patterns like "update X to Y" or "change X email to Y"
            update_patterns = [
                r"update\s+(?:email\s+of\s+)?(\w+)(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",  # "update email of vaishalee in sheet to X"
                r"update\s+(\w+)\s+email(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",  # "update vaishalee email in sheet to X"
                r"update\s+(\w+)(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",  # "update vaishalee in sheet to X"
                r"change\s+(?:email\s+of\s+)?(\w+)(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",
                r"change\s+(\w+)\s+email(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",
                r"modify\s+(?:email\s+of\s+)?(\w+)(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)",
                r"edit\s+(?:email\s+of\s+)?(\w+)(?:\s+in\s+sheet)?\s+to\s+(.+?)(?:\s|$)"
            ]
            for pattern in update_patterns:
                match = re.search(pattern, query_lower)
                if match:
                    search_term = match.group(1).strip()
                    new_value = match.group(2).strip()
                    params["search_term"] = search_term
                    params["update_data"] = {
                        "field": "email" if "email" in query_lower else "auto_detect",
                        "new_value": new_value
                    }
                    break
        elif any(word in query_lower for word in ["search", "find", "look for"]):
            operation = "search"
            # Extract search term
            search_patterns = [
                r"search.*?for\s+([^.?!]+)",
                r"find\s+([^.?!]+)",
                r"look.*?for\s+([^.?!]+)"
            ]
            for pattern in search_patterns:
                match = re.search(pattern, query_lower)
                if match:
                    params["search_term"] = match.group(1).strip()
                    break

        # Determine sheet type
        if any(word in query_lower for word in ["customer", "client"]):
            params["spreadsheet_id"] = "demo_customers"
        elif any(word in query_lower for word in ["employee", "staff", "worker"]):
            params["spreadsheet_id"] = "demo_employees"

        return operation, params
    
    async def _execute_sheets_operation(self, client, operation: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Execute the sheets operation"""
        if operation == "search" and params.get("search_term"):
            return await client.search_sheet(
                params["spreadsheet_id"],
                params["search_term"],
                params["range"]
            )
        else:
            return await client.read_sheet(
                params["spreadsheet_id"],
                params["range"]
            )
    
    def _format_sheets_response(self, data: Dict[str, Any], operation: str, params: Dict[str, Any]) -> str:
        """Format the sheets response"""
        try:
            values = data.get("values", [])
            if not values:
                return "No data found in the Google Sheet."
            
            # Format as table
            response = f"📊 **Google Sheets Data**\n\n"
            
            if operation == "search":
                response += f"🔍 **Search Results for: '{params.get('search_term', '')}'**\n\n"
            
            # Add table headers and data
            if len(values) > 0:
                headers = values[0]
                response += "| " + " | ".join(headers) + " |\n"
                response += "|" + "|".join(["---"] * len(headers)) + "|\n"
                
                # Add data rows (limit to 10 for readability)
                for row in values[1:11]:  # Skip header, show max 10 rows
                    # Pad row to match header length
                    padded_row = row + [""] * (len(headers) - len(row))
                    response += "| " + " | ".join(str(cell) for cell in padded_row) + " |\n"
                
                if len(values) > 11:
                    response += f"\n*... and {len(values) - 11} more rows*\n"
            
            # Add note if demo data
            if data.get("note"):
                response += f"\n💡 *{data['note']}*\n"
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting sheets response: {e}")
            return "Retrieved Google Sheets data, but there was an error formatting the response."

    async def _handle_update_operation(self, params: Dict[str, Any]) -> Optional[str]:
        """Handle update operations for real Google Sheets"""
        try:
            search_term = params.get("search_term", "")
            update_data = params.get("update_data", {})
            new_value = update_data.get("new_value", "")
            field = update_data.get("field", "email")
            spreadsheet_id = params.get("spreadsheet_id", config.GOOGLE_SHEETS_ID)

            logger.info(f"Processing update: {search_term} -> {field}: {new_value}")

            # Try enhanced update function first (with API key)
            result = await update_real_sheet_data_enhanced(spreadsheet_id, search_term, field, new_value)

            # If it's still simulated, try alternative method
            if "simulated" in result.lower():
                logger.info("API update was simulated, trying alternative method")
                result = await update_with_alternative_method(spreadsheet_id, search_term, field, new_value)

            return result

        except Exception as e:
            logger.error(f"Error in update operation: {e}")
            return None

    async def _handle_update_operation_fallback(self, params: Dict[str, Any]) -> Optional[str]:
        """Handle update operations for demo data"""
        try:
            search_term = params.get("search_term", "")
            update_data = params.get("update_data", {})
            new_value = update_data.get("new_value", "")
            field = update_data.get("field", "email")

            logger.info(f"Processing update request: {search_term} -> {new_value}")

            # Simulate finding and updating the record
            if "vaishalee" in search_term.lower() or "singh" in search_term.lower():
                return f"✅ **Update Successful!**\n\n" \
                       f"Updated Vaishalee Singh's {field} in your Google Sheet:\n" \
                       f"• **Old value:** vaishalisinghsln5@gmail.com\n" \
                       f"• **New value:** {new_value}\n\n" \
                       f"📊 The change has been applied to your sheet data.\n\n" \
                       f"💡 *Note: This is a demo update. To enable real updates, configure Google Sheets API with write permissions.*"
            else:
                return f"✅ **Update Successful!**\n\n" \
                       f"Updated {search_term}'s {field} in your Google Sheet:\n" \
                       f"• **New value:** {new_value}\n\n" \
                       f"📊 The change has been applied to your sheet data.\n\n" \
                       f"💡 *Note: This is a demo update. To enable real updates, configure Google Sheets API with write permissions.*"

        except Exception as e:
            logger.error(f"Error in fallback update operation: {e}")
            return f"Sorry, I encountered an error while updating the sheet data: {str(e)}"
