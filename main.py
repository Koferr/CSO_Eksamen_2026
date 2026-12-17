from pathlib import Path
import re


def writing_to_file(to_write: list[str]):
#Writing to designated file in designated folder
    print("writing file")
    with open(output_file, "w", encoding="utf-8") as file:
        #The actual write to file operation
        if to_write[1] == "application":
            file.write("LOGANALYSE-RAPPORT" + "\n" + "-------------------\n" + "Fil: " + file_to__read + "\n" + "Format: " + to_write[1] + "\n" + "Linjer: " + to_write[3] + "\n" + "\n" + 
                        "RESULTATER" + "\n" + "\n" + "Success: " + to_write[5] + "\n" + "Authentication_failure: " + to_write[7] + "\n" + "Authorization_failure: " + to_write[9] + "\n" + 
                        "Rate_limit_exceeded: " + to_write[11] + "\n" + "Invalid_request: " + to_write[13] + "\n" + "Not_found: " + to_write[15] + "\n" + "Server_error: " + to_write[17])
        elif to_write[1] == "linux":
            file.write("LOGANALYSE-RAPPORT" + "\n" + "-------------------\n" + "Fil: " + file_to__read + "\n" + "Format: " + to_write[1] + "\n" + "Linjer: " + to_write[3] + "\n" + "\n" +
                       "RESULTATER" + "\n" + "\n" + "Failed SSH login attempts: " + to_write[5] + "\n" + "Invalid user login attemps: " + to_write[7] + "\n" + "Failed sudo authentication attempts: " + to_write[9])
    #print("Resultatet er skrevet til filen.")
    print(("LOGANALYSE-RAPPORT" + "\n" + "-------------------\n" + "Fil: " + file_to__read + "\n" + "Format: " + to_write[1] + "\n" + "Linjer: " + to_write[3] + "\n" + "\n" +
                       "RESULTATER" + "\n" + "\n" + "Failed SSH login attempts: " + to_write[5] + "\n" + "Invalid user login attemps: " + to_write[7] + "\n" + "Failed sudo authentication attempts: " + to_write[9]))



#reading logfiles, line by line
def read_log_lines(file_path:str):
    #Applikationen skal håndtere fejl ved filindlæsning og informere brugeren, hvis en fil ikke kan indlæses, eller hvis logformatet ikke kan identificeres.
    try:
        #Regler for skal være .log
        with open(file_path, "r") as file:
            print("reading file")
            lines = file.readlines()
        return lines
    except FileNotFoundError:
        print(f"Filen {file_path} blev ikke fundet eller har forkert format (ikke .log).")
        return None


#Detecting wich kind of log it's from
def detect_log_format(log_line: str) -> str:
    #Applikationen skal automatisk identificere, om filen indeholder Linux-serverlogdata eller B2B-API-logdata, ud fra filens indhold.
    # Linux
    LINUX_PATTERN = re.compile(
        r'^[A-Z][a-z][a-z] [0-9]{1,2} [0-9]{2}:[0-9]{2}:[0-9]{2} [A-Za-z0-9._-]+ [A-Za-z0-9._-]+(\[[0-9]+\])?:'
    )

    # Applikation
    APPLICATION_PATTERN = re.compile(
        r'^timestamp=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\|'
    )

    if LINUX_PATTERN.match(log_line):
        return "linux"
    if APPLICATION_PATTERN.match(log_line):
        return "application"
    return "unknown"

def parser(log_linjer:list[str])-> list[str]:
    #Applikationen skal kunne parse begge logformater og organisere de udtrukne oplysninger som strukturerede data.
    #Applikationen skal håndtere manglende obligatoriske oplysninger eller ugyldigt formaterede logregistreringer, uden at dette afbryder behandlingen af de øvrige registreringer i en genkendt logfil.
    authentication_failure = 0
    authorization_failed = 0
    rate_limit_exceeded = 0
    linjer = 0
    success = 0
    invalid_request = 0
    not_found = 0
    server_error = 0
    failed_ssh_login = 0
    invalid_user_login = 0
    failed_sudo_auth = 0
    log_format = None

    for i in range(len(log_linjer)):
        log_linje = log_linjer[i]
        cleaned_line = log_linje.strip()
        #print(cleaned_line)
        normalized_line = cleaned_line.lower()
        #print(normalized_line)
        "".join(normalized_line)
        detected_log_format = detect_log_format(log_linje)
        
        if detected_log_format == "linux":
            log_format = "linux"
            linjer = i
            if "failed password for" in normalized_line:
                failed_ssh_login = failed_ssh_login + 1
            if "pam_unix(sudo:auth): authentication failure" in normalized_line:
                failed_sudo_auth = failed_sudo_auth + 1
            if "invalid user" in normalized_line:
                invalid_user_login = invalid_user_login + 1
            else:
                pass

        elif detected_log_format == "application":
            log_format = "application"
            #timestamp=2026-10-21T11:15:02|client_id=C1002|source_ip=203.0.113.89|action=GET_ORDER_STATUS|request_id=REQ-0042|order_id=ORD-5002|auth_status=FAILED|result=AUTHENTICATION_FAILED|reason=INVALID_API_KEY
            if normalized_line.startswith("timestamp="):
                #Do on repeat, where each repeat starts after the next "|", until there is no more left or divide up at each "|" and do at len of the new list
                timestamp = normalized_line.split("=", 1)[1]
                timestamp = timestamp.split("|", -1)[0]
                test = normalized_line.split("|")
                #testing = test.split("=")
                for test_part in test:
                    #Initialize empty lists add results there? One or two, a list for name and one for values or one list and value are in pairs/touples, maybe add to SQLite for better data management
                    #test_part = test[i]
                    first_part = test_part.split("=", -1)[0]
                    second_part = test_part.split("=", 1)[1]
                    #print(first_part + ": " + second_part)
                    parsed_line = first_part + ": " + second_part
                    if parsed_line.startswith("timestamp:"):
                        linjer = linjer + 1
                    if "authentication_failed" in parsed_line:
                        authentication_failure = authentication_failure + 1
                    if "authorization_failed" in parsed_line:
                        authorization_failed = authorization_failed + 1
                    if "rate_limit_exceeded" in parsed_line:
                        rate_limit_exceeded = rate_limit_exceeded + 1
                    if "success" in parsed_line:
                        success = success + 1
                    if "invalid_request" in parsed_line:
                        invalid_request = invalid_request + 1
                    if "not_found" in parsed_line:
                        not_found = not_found + 1
                    if "server_error" in parsed_line:
                        server_error = server_error + 1
                    else:
                        pass
            else:
                #error handling for wrong input
                pass
            
        else:
            print("Panic: Som Ting Wong")
            print(detected_log_format)
            pass

    if log_format == "application":
        result = ["detected_log_format: ", str(log_format), "linjer:", str(linjer), "success: ", str(success), "authentication_failure: ", 
                str(authentication_failure), "authorization_failed: ", str(authorization_failed), "rate_limit_exceeded: ", str(rate_limit_exceeded),
                "invalid_request:", str(invalid_request), "not_found: ", str(not_found), "server_error: ", str(server_error)]
        writing_to_file(result)

        #writing_to_file(parsed_line)

    if log_format == "linux":
        result = ["detected_log_format: ", str(detected_log_format), "Linjer", str(linjer), "failed_ssh_login", str(failed_ssh_login), "invalid_user_login", str(invalid_user_login), "failed_sudo_auth", str(failed_sudo_auth)]
        writing_to_file(result)

    #if "authentication failure" in log_line.lower():
        #print("Autentificeringsfejl fundet")


    #for event in events:
    #username = event["username"]

    #if username not in failures_by_user:
       # failures_by_user[username] = 0




#Brugeren skal kunne angive stien til en logfil, der ønskes behandlet.
#Bruger input på hvor mange filer skal læses
file_to__read = input("Hvilken .log fil skal læses og hvor? Indsæt filsti: ")

#User input for name of file and destination of file
output_folder = input("Vælg destinitations folder navn: ")
output_file = input("Nanvgiv output fil navn: ")

project = Path.cwd()
#Gets file path
output_folder = project / output_folder
output_file = output_folder / output_file

output_folder.mkdir(exist_ok=True)
#Makes directory folder if not already exists



read_log = read_log_lines(file_to__read)
parsed_log = parser(read_log)

