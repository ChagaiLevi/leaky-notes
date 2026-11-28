#!/bin/bash

B="http://127.0.0.1:3001"
F="Code: %{http_code}\nsize: %{size_download}\ntime: %{time_total}\n"
# read -r -p "command? " name

# 1. Build the command array (using -X POST, $B for URL, and -w "$F")
if [[ "$1" == "preapere" ]]; then
  alice=(curl -X POST -H "username: alice" -H "password: dummy-alice-password" -c alice.jar -s -i -w "$F" "$B/api/login")
  bob=(curl -X POST -H "username: bob" -H "password: dummy-bob-password" -c bob.jar -s -i -w "$F" "$B/api/login")

  # 2. Print the full command to the console
  echo "Running: ${alice[*]}"
  echo "Running: ${bob[*]}"

  # 3. Execute the command
  "${alice[@]}"
  "${bob[@]}"
elif [[ "$1" == "login" ]]; then
  commandWithNoDeatils=(curl -X POST -s -i -w "\n$F" -H "username: alice" -H "password: dummy-alice-password" "$B/api/login")
  commandUnknown=(curl -X POST -s -i -w "\n$F" -H "username: alice" -H "password: dummy-alice-password" "$B/api/login")

  echo "Running: ${commandWithNoDeatils[*]}"
  echo "Running: ${commandUnknown[*]}"

  "${commandWithNoDeatils[@]}" > login-with-no-deatils.txt
  "${commandUnknown[@]}" > login-success.txt

  for i in {1..5}; do
    command=(curl -X POST -s -i -w "\n$F\n" -H "username: alice" -H "password: dummy-alice" "$B/api/login")

    "${command[@]}" >> login-with-wrong-password.txt
    echo "${i}rd time"
  done

  for i in {1..5}; do
    command=(curl -X POST -s -i -w "\n$F\n" -H "username: me" -H "password: dummy-alice" "$B/api/login")

    "${command[@]}" >> login-wrong.txt
    echo "${i}rd time"
  done
elif [[ "$1" == "users" ]]; then
  number=2
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$number")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$number")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$number")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> number2.txt

  number=3
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$number")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$number")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$number")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> number3.txt

  number=99
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$number")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$number")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$number")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> number99.txt
elif [[ "$1" == "home" ]]; then
  name="me"
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$name")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$name")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$name")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> me.txt

  name="products"
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$name")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$name")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$name")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> products.txt

  name="comments"
  unknown=(curl -s -i -H "Content-Type: application/json" -w "\n$F\n" "$B/api/users/$name")
  alice=(curl -s -i -H "Content-Type: application/json" -b alice.jar -w "\n$F\n" "$B/api/users/$name")
  bob=(curl -s -i -H "Content-Type: application/json" -b bob.jar -w "\n$F\n" "$B/api/users/$name")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> comments.txt
elif [[ "$1" == "comment" ]]; then
  name="comments"
  unknown=(curl -s -i -H "Content-Type: application/json" -d '{addComment: {name: "attacker", body: "Hello World!"}}' -w "\n$F\n" "$B/api/$name")
  alice=(curl -s -i -H "Content-Type: application/json" -d '{addComment: {name: "attacker", body: "Hello World!"}}' -b alice.jar -w "\n$F\n" "$B/api/$name")
  bob=(curl -s -i -H "Content-Type: application/json" -d '{addComment: {name: "attacker", body: "Hello World!"}}' -b bob.jar -w "\n$F\n" "$B/api/$name")
  {
    "${unknown[@]}"
    "${alice[@]}"
    "${bob[@]}"
  } >> comment.txt
  echo "hello"
elif [[ "$1" == "clean" ]]; then
  THIS_SCRIPT=$(basename "$0")

  # Find and delete all files in the current directory except this script and simple-cmd.sh
  find . -maxdepth 1 -type f \
    ! -name "$THIS_SCRIPT" \
      ! -name "alice.jar" \
        ! -name "bob.jar" \
    -delete
fi