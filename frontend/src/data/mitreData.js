export const mitreTactics = [
  {
    id: 'TA0001',
    name: 'Initial Access',
    description: 'The adversary is trying to get into your network.',
    techniques: [
      { id: 'T1189', name: 'Drive-by Compromise', description: 'Adversaries may gain access to a system through a user visiting a website over the normal course of browsing.' },
      { id: 'T1190', name: 'Exploit Public-Facing Application', description: 'Adversaries may attempt to take advantage of a weakness in an Internet-facing computer or program using software, data, or commands in order to cause unintended or unanticipated behavior.' },
      { id: 'T1566', name: 'Phishing', description: 'Adversaries may send phishing messages to gain access to victim systems. All forms of phishing are electronically delivered social engineering.' }
    ]
  },
  {
    id: 'TA0002',
    name: 'Execution',
    description: 'The adversary is trying to run malicious code.',
    techniques: [
      { id: 'T1059', name: 'Command and Scripting Interpreter', description: 'Adversaries may abuse command and script interpreters to execute commands, scripts, or binaries.' },
      { id: 'T1203', name: 'Exploitation for Client Execution', description: 'Adversaries may exploit software vulnerabilities in client applications to execute code.' },
      { id: 'T1569', name: 'System Services', description: 'Adversaries may abuse system services or daemons to execute commands or programs.' }
    ]
  },
  {
    id: 'TA0003',
    name: 'Persistence',
    description: 'The adversary is trying to maintain their foothold.',
    techniques: [
      { id: 'T1098', name: 'Account Manipulation', description: 'Adversaries may manipulate accounts to maintain access to victim systems.' },
      { id: 'T1136', name: 'Create Account', description: 'Adversaries may create an account to maintain access to victim systems.' },
      { id: 'T1543', name: 'Create or Modify System Process', description: 'Adversaries may create or modify system-level processes to repeatedly execute malicious payloads.' }
    ]
  },
  {
    id: 'TA0004',
    name: 'Privilege Escalation',
    description: 'The adversary is trying to gain higher-level permissions.',
    techniques: [
      { id: 'T1548', name: 'Abuse Elevation Control Mechanism', description: 'Adversaries may circumvent mechanisms designed to control elevate privileges to gain higher-level permissions.' },
      { id: 'T1134', name: 'Access Token Manipulation', description: 'Adversaries may modify access tokens to operate under a different user or system security context to perform actions and bypass access controls.' },
      { id: 'T1068', name: 'Exploitation for Privilege Escalation', description: 'Adversaries may exploit software vulnerabilities in an attempt to elevate privileges.' }
    ]
  },
  {
    id: 'TA0005',
    name: 'Defense Evasion',
    description: 'The adversary is trying to avoid being detected.',
    techniques: [
      { id: 'T1140', name: 'Deobfuscate/Decode Files or Information', description: 'Adversaries may use Obfuscated Files or Information to hide artifacts of an intrusion from analysis.' },
      { id: 'T1070', name: 'Indicator Removal', description: 'Adversaries may delete or modify artifacts generated within systems to remove evidence of their presence or hinder defenses.' },
      { id: 'T1036', name: 'Masquerading', description: 'Adversaries may attempt to manipulate features of their artifacts to make them appear legitimate or benign to users and/or security tools.' }
    ]
  },
  {
    id: 'TA0006',
    name: 'Credential Access',
    description: 'The adversary is trying to steal account names and passwords.',
    techniques: [
      { id: 'T1110', name: 'Brute Force', description: 'Adversaries may use brute force techniques to attempt access to accounts when passwords are unknown or when password hashes are obtained.' },
      { id: 'T1555', name: 'Credentials from Password Stores', description: 'Adversaries may search for common password storage locations to obtain user credentials.' },
      { id: 'T1003', name: 'OS Credential Dumping', description: 'Adversaries may attempt to dump credentials to obtain account login and credential material, normally in the form of a hash or a clear text password.' }
    ]
  },
  {
    id: 'TA0007',
    name: 'Discovery',
    description: 'The adversary is trying to figure out your environment.',
    techniques: [
      { id: 'T1087', name: 'Account Discovery', description: 'Adversaries may attempt to get a listing of accounts on a system or within an environment.' },
      { id: 'T1083', name: 'File and Directory Discovery', description: 'Adversaries may enumerate files and directories or may search in specific locations of a host or network share for certain information.' },
      { id: 'T1046', name: 'Network Service Discovery', description: 'Adversaries may attempt to get a listing of services listening on remote hosts and local network infrastructure devices.' }
    ]
  },
  {
    id: 'TA0008',
    name: 'Lateral Movement',
    description: 'The adversary is trying to move through your environment.',
    techniques: [
      { id: 'T1210', name: 'Exploitation of Remote Services', description: 'Adversaries may exploit remote services to gain unauthorized access to internal systems.' },
      { id: 'T1570', name: 'Lateral Tool Transfer', description: 'Adversaries may transfer tools or other files between systems in a compromised environment.' },
      { id: 'T1021', name: 'Remote Services', description: 'Adversaries may use Valid Accounts to log into a service specifically designed to accept remote connections, such as telnet, SSH, and VNC.' }
    ]
  },
  {
    id: 'TA0009',
    name: 'Collection',
    description: 'The adversary is trying to gather data of interest to their goal.',
    techniques: [
      { id: 'T1560', name: 'Archive Collected Data', description: 'Adversaries may compress and/or encrypt data that is collected prior to exfiltration.' },
      { id: 'T1119', name: 'Automated Collection', description: 'Adversaries may automate collection of data from a system or an environment.' },
      { id: 'T1005', name: 'Data from Local System', description: 'Adversaries may search local system sources, such as file systems and configuration files or local databases, to find files of interest and sensitive data.' }
    ]
  },
  {
    id: 'TA0011',
    name: 'Command and Control',
    description: 'The adversary is trying to communicate with compromised systems to control them.',
    techniques: [
      { id: 'T1071', name: 'Application Layer Protocol', description: 'Adversaries may communicate using application layer protocols to avoid detection/network filtering by blending in with existing traffic.' },
      { id: 'T1132', name: 'Data Encoding', description: 'Adversaries may encode data to make the content of command and control traffic more difficult to detect.' },
      { id: 'T1090', name: 'Proxy', description: 'Adversaries may use a connection proxy to direct network traffic between systems or act as an intermediary for network communications to a command and control server to avoid direct connections to their infrastructure.' }
    ]
  },
  {
    id: 'TA0010',
    name: 'Exfiltration',
    description: 'The adversary is trying to steal data.',
    techniques: [
      { id: 'T1020', name: 'Automated Exfiltration', description: 'Adversaries may compress and/or encrypt data that is collected locally via automated scripts and exfiltrate it.' },
      { id: 'T1041', name: 'Exfiltration Over C2 Channel', description: 'Adversaries may steal data by exfiltrating it over an existing command and control channel.' },
      { id: 'T1048', name: 'Exfiltration Over Alternative Protocol', description: 'Adversaries may steal data by exfiltrating it over a different protocol than that of the existing command and control channel.' }
    ]
  },
  {
    id: 'TA0040',
    name: 'Impact',
    description: 'The adversary is trying to manipulate, interrupt, or destroy your systems and data.',
    techniques: [
      { id: 'T1531', name: 'Account Access Removal', description: 'Adversaries may interrupt availability of system and network resources by inhibiting access to accounts utilized by legitimate users.' },
      { id: 'T1485', name: 'Data Destruction', description: 'Adversaries may destroy data and files on specific systems or in large numbers on a network to interrupt availability to systems, services, and network resources.' },
      { id: 'T1490', name: 'Inhibit System Recovery', description: 'Adversaries may delete or remove built-in data and turn off services designed to aid in the recovery of a corrupted system to prevent recovery.' }
    ]
  }
];
