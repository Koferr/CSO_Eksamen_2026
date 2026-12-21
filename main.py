from pathlib import Path
import re


#To writes, en til overblik og linje referencer med fejl, en anden til det saniteret data samt linjenummer


def intro_writing_to_file(to_write: list[str]) -> None:
#Writing to designated file in designated folder
    print("Writing file")
    with open(output_file, "w", encoding="utf-8") as file:
        #The actual write to file operation, only happens if valid type detected, will not be called otherwise
        if to_write[1] == "application":
            #Skrivning hvis application (B2B) er blevet fundet
            file.write("LOGANALYSE-RAPPORT" + "\n" + "-------------------\n" + "Fil: " + file_to__read + "\n" +
                        "Format: " + to_write[1] + "\n" + "Linjer: " + to_write[3] + "\n" + "\n" + 
                        "RESULTATER" + "\n" + "\n" + "Success: " + to_write[5] + "\n" + "Authentication_failure: " 
                        + to_write[7] + "\n" + "Authorization_failure: " + to_write[9] + "\n" + "Rate_limit_exceeded: "
                          + to_write[11] + "\n" + "Invalid_request: " + to_write[13] + "\n" + "Not_found: " + to_write[15]
                            + "\n" + "Server_error: " + to_write[17] + "\n" + "\n")
        elif to_write[1] == "linux":
            #Skrivning hvis linux er blevet fundet
            file.write("LOGANALYSE-RAPPORT" + "\n" + "-------------------\n" + "Fil: " + file_to__read + "\n"
                        + "Format: " + to_write[1] + "\n" + "Linjer: " + to_write[3] + "\n" + "\n" +
                       "RESULTATER" + "\n" + "\n" + "Failed SSH login attempts: " + to_write[5] + "\n"
                         + "Invalid user login attemps: " + to_write[7] + "\n" + "Failed sudo authentication attempts: "
                           + to_write[9] + "\n" + "\n")

def line_writing_to_file(line_writing: list[str], notes: list[str]) -> None:
    #Adding line markers, incident markers and the sanitized outputs
    i = 0
    with open(output_file, "a", encoding="utf-8") as file:
        for line in line_writing:
            if line.startswith("timestamp:"):
                "\n"
            file.write(str(i) + " " + notes[i] + ":           " + line + "\n")
            i = i + 1


#reading logfiles, line by line
def read_log_lines(file_path:str) -> list[str]:
    #Applikationen skal håndtere fejl ved filindlæsning og informere brugeren, hvis en fil ikke kan indlæses, eller hvis logformatet ikke kan identificeres.
    if file_path.endswith(".log"):
    #Der tjekkes for om filen er en .log fil
        try:
            #Error handling, prøver at åbne filen, hvis ja, fortsætter vi med at læse filen.
            with open(file_path, "r") as file:
            #Filen åbnes i læs og læses per linje som sættes i en liste.
                print("Reading file")
                lines = file.readlines()
            return lines
        except FileNotFoundError:
            #Error handling, hvis nej kaldes en error og der gives noget ekstra information. Fil læsningen stoppes.
            print(f"Filen {file_path} blev ikke fundet eller eksisterer ikke.")
            return None
    else:
        print("Den indsatte fil(sti) var ikke en .log fil.")
        return None


#Detecting wich kind of log it's from
def detect_log_format(log_line: str) -> str:
    #Applikationen skal automatisk identificere, om filen indeholder Linux-serverlogdata eller B2B-API-logdata, ud fra filens indhold.
    # Linux
    LINUX_PATTERN = re.compile(
        r'^[A-Z][a-z][a-z] [0-9]{1,2} [0-9]{2}:[0-9]{2}:[0-9]{2} [A-Za-z0-9._-]+ [A-Za-z0-9._-]+(\[[0-9]+\])?:'
    )

    # Applikation (B2B)
    APPLICATION_PATTERN = re.compile(
        r'^timestamp=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\|'
    )

    if LINUX_PATTERN.match(log_line):
        return "linux"
    elif APPLICATION_PATTERN.match(log_line):
        return "application"
    else:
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
    notes = []
    parsed_lines = []

    for i in range(len(log_linjer)):
        #For loop
        log_linje = log_linjer[i]
        cleaned_line = log_linje.strip()
        normalized_line = cleaned_line.lower()
        "".join(normalized_line)
        #Cleaning up the input
        
        detected_log_format = detect_log_format(log_linje)
        
        if detected_log_format == "linux":
            #Parsing af linux typer af data
            log_format = "linux"
            linjer = i
            if "failed password for" in normalized_line:
                failed_ssh_login = failed_ssh_login + 1
                failure_note = "SSH login attempt"
            elif "pam_unix(sudo:auth): authentication failure" in normalized_line:
                failed_sudo_auth = failed_sudo_auth + 1
                failure_note = "Failed sudo authentication"
            elif "invalid user" in normalized_line:
                invalid_user_login = invalid_user_login + 1
                failure_note = "Login attempt for unkown user"
            else:
                failure_note = ""
            notes.append(failure_note)
            parsed_lines.append(normalized_line)

        elif detected_log_format == "application":
            #parsing af application (B2B) typer af data
            log_format = "application"
            if normalized_line.startswith("timestamp="):
                #Tjekker om sktruren er på linjen, i tildfælde af tomme eller ellers forkert data linje
                final_line = normalized_line.split("|")
                #Opdeling af en linje i mindre stykker i en liste til at strukturer det mere læseligt
                for part in final_line:
                    first_part = part.split("=", -1)[0]
                    second_part = part.split("=", 1)[1]
                    parsed_line = first_part + ": " + second_part
                    if parsed_line.startswith("timestamp:"):
                        linjer = linjer + 1
                    elif "authentication_failed" in parsed_line:
                        authentication_failure = authentication_failure + 1
                        failure_note = "authentication failure"
                    elif "authorization_failed" in parsed_line:
                        authorization_failed = authorization_failed + 1
                        failure_note = "authorization failure"
                    elif "rate_limit_exceeded" in parsed_line:
                        rate_limit_exceeded = rate_limit_exceeded + 1
                        failure_note = "rate limit exceeded"
                    elif "success" in parsed_line:
                        success = success + 1
                        failure_note = "successful operation"
                    elif "invalid_request" in parsed_line:
                        invalid_request = invalid_request + 1
                        failure_note = "invalid request"
                    elif "not_found" in parsed_line:
                        not_found = not_found + 1
                        failure_note = "not found"
                    elif "server_error" in parsed_line:
                        server_error = server_error + 1
                        failure_note = "server error"
                    else:
                        failure_note = ""
                    notes.append(failure_note)
                    parsed_lines.append(parsed_line)
            else:
                #Håndtering hvis type af linjen ikke kunne identificeres eller ellers fejl i starten af dataen, tomme else statements er ikke nødvendig i python.
                pass
            
        else:
            #Men de kan være brugbare til at se hvor if statements stopper i kode.
            pass

    if log_format == "application":
        #Endt parsing, output sendes til fil skriving
        result = ["detected_log_format: ", str(log_format), "linjer:", str(linjer), "success: ", str(success), "authentication_failure: ", 
                str(authentication_failure), "authorization_failed: ", str(authorization_failed), "rate_limit_exceeded: ", str(rate_limit_exceeded),
                "invalid_request:", str(invalid_request), "not_found: ", str(not_found), "server_error: ", str(server_error)]
        intro_writing_to_file(result)
        line_writing_to_file(parsed_lines, notes)

    elif log_format == "linux":
        #Endt parsing, output sendes til fil skriving
        result = ["detected_log_format: ", str(detected_log_format), "Linjer", str(linjer), "failed_ssh_login",
                   str(failed_ssh_login), "invalid_user_login", str(invalid_user_login), "failed_sudo_auth", str(failed_sudo_auth)]
        intro_writing_to_file(result)
        line_writing_to_file(parsed_lines, notes)

    else:
        #Error handling til tomme eller forkert strukturede .log filer
        print("Panic: Som Ting Wong, er .log filen tom? Eller har den en anden strukturering end eksemplerne?")
        print(detected_log_format)

#Brugeren skal kunne angive stien til en logfil, der ønskes behandlet.
file_to__read = input("Hvilken .log fil skal læses og hvor? Indsæt filsti: ")

#User input for name of file and destination of file
output_folder = input("Vælg destinitations folder navn: ")
output_file = input("Nanvgiv output fil navn: ")

project = Path.cwd()
#Gets file path

output_folder = project / output_folder
output_file = output_folder / output_file
#Builds output file path

output_folder.mkdir(exist_ok=True)
#Makes directory folder if not already exists

read_log = read_log_lines(file_to__read)
if read_log == None:
        pass
else:
    parsed_log = parser(read_log)

