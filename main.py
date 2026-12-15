from pathlib import Path
import re


#Writing to designated file in designated folder
def writing_to_file():
    
    project = Path.cwd()

    output_folder = input("Vælg destinitations folder")
    output_file = input("Nanvgiv output fil navn")
    
    output_folder = project / output_folder
    output_file = output_folder / output_file

    output_folder.mkdir(exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as file:
        #Fra log fil læsningen
        file.write("Første registrerede hændelse\n")
        file.write("Anden registrerede hændelse\n")

    print("Resultatet er skrevet til filen.")



#reading logfiles, line by line
def read_log_lines(file_path):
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
    # Linux:  Oct 21 08:02:14 server01 sshd[1842]:
    LINUX_PATTERN = re.compile(
        r'^[A-Z][a-z][a-z] [0-9]{1,2} [0-9]{2}:[0-9]{2}:[0-9]{2} [A-Za-z0-9._-]+ [A-Za-z0-9._-]+(\[[0-9]+\])?:'
    )

    # Applikation:  timestamp=2026-10-21T08:05:40|...
    APPLICATION_PATTERN = re.compile(
        r'^timestamp=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\|'
    )

    if LINUX_PATTERN.match(log_line):
        return "linux"
    if APPLICATION_PATTERN.match(log_line):
        return "application"
    return "unknown"

def parser(log_linjer:list[str]):
    #Applikationen skal kunne parse begge logformater og organisere de udtrukne oplysninger som strukturerede data.
    #Applikationen skal håndtere manglende obligatoriske oplysninger eller ugyldigt formaterede logregistreringer, uden at dette afbryder behandlingen af de øvrige registreringer i en genkendt logfil.    
    
    for i in range(len(log_linjer)):
        log_linje = log_linjer[i]
        cleaned_line = log_linje.strip()
        #print(cleaned_line)
        normalized_line = cleaned_line.lower()
        #print(normalized_line)
        "".join(normalized_line)
        detected_log_format = detect_log_format(log_linje)
        if detected_log_format == "linux":
            for index, part in enumerate(normalized_line):
                for part in normalized_line.split():
                    if part.startswith("oct"):
                        print(part + " Linux server")
                        pass
                    else:
                        #print("failure with " + part)
                        pass
        elif detected_log_format == "application":
            #timestamp=2026-10-21T11:15:02|client_id=C1002|source_ip=203.0.113.89|action=GET_ORDER_STATUS|request_id=REQ-0042|order_id=ORD-5002|auth_status=FAILED|result=AUTHENTICATION_FAILED|reason=INVALID_API_KEY
                if normalized_line.startswith("timestamp="):
                    timestamp = normalized_line.split("=", 1)[1]
                    client_id = timestamp.split("=", 1)[1]
                    source_ip = client_id.split("=", 1)[1]
                    action = source_ip.split("=", 1)[1]
                    request_id = action.split("=", 1)[1]
                    #order_id = request_id.split("=", 1)[1]
                    auth_status = order_id.split("=", 1)[1]
                    result = auth_status.split("=", 1)[1]
                    #reason = result.split("=", 1)[1]
                    print(timestamp + client_id + source_ip + action + request_id + auth_status + result + " b2b api")
                    pass
                else:
                    #print("failure with " + part)
                    pass
        else:
            print("Panic: Some Ting Wong")


    #if "authentication failure" in log_line.lower():
        #print("Autentificeringsfejl fundet")


    #for event in events:
    #username = event["username"]

    #if username not in failures_by_user:
       # failures_by_user[username] = 0




#Brugeren skal kunne angive stien til en logfil, der ønskes behandlet.
#Bruger input på hvor mange filer skal læses
file_to__read = input("Hvilken .log fil skal læses og hvor? Indsæt filsti: ")

read_log = read_log_lines(file_to__read)
parsed_log = parser(read_log)
