from fastapi import FastAPI, Request
import json

app = FastAPI(title="Kapture Finance Mock API")


# ============================================================
# MOCK CUSTOMER DATABASE
# ============================================================

CUSTOMERS = {
    "Rahul Sharma": {
        "verification_value": "1234",
        "customer_id": "CUS001",
        "loan_type": "Personal Loan",
        "overdue_amount": 8499,
        "days_past_due": 12
    }
}


# ============================================================
# VERIFIED CUSTOMER STORE
# ============================================================
#
# For this take-home assignment, we use an in-memory store.
#
# Production:
# Use a real session/database and associate verification
# with the actual call/session ID.
#
# Example:
# VERIFIED_CUSTOMERS = {
#     "CUS001": True
# }
#
# ============================================================

VERIFIED_CUSTOMERS = {}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_tool_calls(body):
    """
    Extract Vapi tool calls from the request.
    """
    return body.get("message", {}).get("toolCallList", [])


def get_arguments(tool_call):
    """
    Vapi may send function arguments as either:
    1. a Python/dict object
    2. a JSON string
    """

    function_data = tool_call.get("function", {})

    arguments = function_data.get("arguments", {})

    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return {}

    if not isinstance(arguments, dict):
        return {}

    return arguments


def tool_result(tool_call_id, result):
    """
    Format a Vapi tool result.
    """

    return {
        "toolCallId": tool_call_id,
        "result": json.dumps(result)
    }


def find_customer_by_id(customer_id):
    """
    Find customer record using customer_id.
    """

    for name, data in CUSTOMERS.items():
        if data["customer_id"] == customer_id:
            return data

    return None


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return {
        "message": "Kapture Finance Mock API is running"
    }


# ============================================================
# VERIFY CUSTOMER
# ============================================================

@app.post("/verify-customer")
async def verify_customer(request: Request):

    body = await request.json()

    print("\n================================================")
    print("VERIFY CUSTOMER")
    print("================================================")
    print(json.dumps(body, indent=2))

    tool_calls = get_tool_calls(body)

    results = []

    for tool_call in tool_calls:

        tool_call_id = tool_call.get("id")

        arguments = get_arguments(tool_call)

        customer_name = arguments.get("customer_name")
        verification_value = arguments.get("verification_value")

        print("\n----- CUSTOMER VERIFICATION -----")
        print("Customer:", customer_name)
        print("Verification value:", verification_value)

        customer = CUSTOMERS.get(customer_name)

        # ----------------------------------------------------
        # VERIFY
        # ----------------------------------------------------

        if (
            customer
            and str(customer["verification_value"]) == str(verification_value)
        ):

            customer_id = customer["customer_id"]

            # Store successful authentication.
            VERIFIED_CUSTOMERS[customer_id] = True

            result = {
                "verified": True,
                "customer_id": customer_id
            }

            print("RESULT: VERIFIED")
            print("Customer ID:", customer_id)

        else:

            result = {
                "verified": False,
                "customer_id": None
            }

            print("RESULT: VERIFICATION FAILED")

        results.append(
            tool_result(
                tool_call_id,
                result
            )
        )

    return {
        "results": results
    }


# ============================================================
# GET ACCOUNT DETAILS
# ============================================================

@app.post("/get-account-details")
async def get_account_details(request: Request):

    body = await request.json()

    print("\n================================================")
    print("GET ACCOUNT DETAILS")
    print("================================================")
    print(json.dumps(body, indent=2))

    tool_calls = get_tool_calls(body)

    results = []

    for tool_call in tool_calls:

        tool_call_id = tool_call.get("id")

        arguments = get_arguments(tool_call)

        customer_id = arguments.get("customer_id")

        print("\n----- ACCOUNT RETRIEVAL -----")
        print("Customer ID:", customer_id)

        # ----------------------------------------------------
        # SECURITY CHECK
        # ----------------------------------------------------

        if not customer_id:

            result = {
                "success": False,
                "error": "customer_id is required."
            }

            print("RESULT: CUSTOMER ID MISSING")

        elif not VERIFIED_CUSTOMERS.get(customer_id):

            result = {
                "success": False,
                "error": "Customer is not verified."
            }

            print("RESULT: ACCESS DENIED")
            print("Reason: Customer has not been verified.")

        else:

            customer = find_customer_by_id(customer_id)

            if customer:

                result = {
                    "success": True,
                    "customer_id": customer_id,
                    "loan_type": customer["loan_type"],
                    "overdue_amount": customer["overdue_amount"],
                    "days_past_due": customer["days_past_due"]
                }

                print("RESULT: ACCOUNT DETAILS RETURNED")
                print("Loan type:", customer["loan_type"])
                print("Overdue amount:", customer["overdue_amount"])
                print("Days past due:", customer["days_past_due"])

            else:

                result = {
                    "success": False,
                    "error": "Customer account not found."
                }

                print("RESULT: CUSTOMER NOT FOUND")

        results.append(
            tool_result(
                tool_call_id,
                result
            )
        )

    return {
        "results": results
    }


# ============================================================
# LOG PROMISE TO PAY
# ============================================================

@app.post("/log-promise-to-pay")
async def log_promise_to_pay(request: Request):

    body = await request.json()

    print("\n================================================")
    print("LOG PROMISE TO PAY")
    print("================================================")
    print(json.dumps(body, indent=2))

    tool_calls = get_tool_calls(body)

    results = []

    for tool_call in tool_calls:

        tool_call_id = tool_call.get("id")

        arguments = get_arguments(tool_call)

        print("\n----- PAYMENT PROMISE -----")
        print("Arguments:", arguments)

        amount = arguments.get("amount")
        promise_date = arguments.get("promise_date")
        customer_id = arguments.get("customer_id")

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        if not amount:
            result = {
                "success": False,
                "error": "Payment amount is required."
            }

            print("RESULT: FAILED - AMOUNT MISSING")

        elif not promise_date:
            result = {
                "success": False,
                "error": "Promise date is required."
            }

            print("RESULT: FAILED - DATE MISSING")

        elif customer_id and not VERIFIED_CUSTOMERS.get(customer_id):
            result = {
                "success": False,
                "error": "Customer is not verified."
            }

            print("RESULT: FAILED - CUSTOMER NOT VERIFIED")

        else:

            # Mock successful PTP creation.
            result = {
                "success": True,
                "promise_id": "PTP001",
                "amount": amount,
                "promise_date": promise_date
            }

            print("RESULT: PROMISE TO PAY RECORDED")
            print("Amount:", amount)
            print("Promise date:", promise_date)

        results.append(
            tool_result(
                tool_call_id,
                result
            )
        )

    return {
        "results": results
    }


# ============================================================
# SEND PAYMENT LINK
# ============================================================

@app.post("/send-payment-link")
async def send_payment_link(request: Request):

    body = await request.json()

    print("\n================================================")
    print("SEND PAYMENT LINK")
    print("================================================")
    print(json.dumps(body, indent=2))

    tool_calls = get_tool_calls(body)

    results = []

    for tool_call in tool_calls:

        tool_call_id = tool_call.get("id")

        arguments = get_arguments(tool_call)

        channel = arguments.get("channel")
        customer_id = arguments.get("customer_id")

        print("\n----- PAYMENT LINK -----")
        print("Channel:", channel)
        print("Customer ID:", customer_id)

        # ----------------------------------------------------
        # CHANNEL VALIDATION
        # ----------------------------------------------------

        if channel not in ["sms", "whatsapp"]:

            result = {
                "success": False,
                "error": "Unsupported channel. Use sms or whatsapp."
            }

            print("RESULT: INVALID CHANNEL")

        elif customer_id and not VERIFIED_CUSTOMERS.get(customer_id):

            result = {
                "success": False,
                "error": "Customer is not verified."
            }

            print("RESULT: CUSTOMER NOT VERIFIED")

        else:

            result = {
                "success": True,
                "message": f"Payment link sent successfully via {channel}."
            }

            print("RESULT: PAYMENT LINK SENT")

        results.append(
            tool_result(
                tool_call_id,
                result
            )
        )

    return {
        "results": results
    }


# ============================================================
# MARK DISPOSITION
# ============================================================

@app.post("/mark-disposition")
async def mark_disposition(request: Request):

    body = await request.json()

    print("\n================================================")
    print("MARK DISPOSITION")
    print("================================================")
    print(json.dumps(body, indent=2))

    tool_calls = get_tool_calls(body)

    results = []

    allowed_dispositions = {
        "PROMISE_TO_PAY",
        "CANNOT_PAY",
        "DISPUTE",
        "ALREADY_PAID",
        "WRONG_PERSON",
        "CALLBACK_REQUEST",
        "DO_NOT_CALL",
        "HOSTILE",
        "VERIFICATION_FAILED",
        "OTHER"
    }

    for tool_call in tool_calls:

        tool_call_id = tool_call.get("id")

        arguments = get_arguments(tool_call)

        disposition = arguments.get("disposition")
        notes = arguments.get("notes", "")
        customer_id = arguments.get("customer_id")

        print("\n----- DISPOSITION -----")
        print("Disposition:", disposition)
        print("Notes:", notes)
        print("Customer ID:", customer_id)

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        if disposition not in allowed_dispositions:

            result = {
                "success": False,
                "error": (
                    "Invalid disposition. "
                    f"Allowed values: {sorted(allowed_dispositions)}"
                )
            }

            print("RESULT: INVALID DISPOSITION")

        else:

            result = {
                "success": True,
                "disposition_id": "DISP001",
                "disposition": disposition
            }

            print("RESULT: DISPOSITION RECORDED")

        results.append(
            tool_result(
                tool_call_id,
                result
            )
        )

    return {
        "results": results
    }