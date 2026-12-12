### 1 - Start Kakfa in local 
```
1 - start: cd ~/Kafka && bin/kafka-server-start.sh config/kraft/reconfig-server.properties
2 - verify: nc -vz localhost 9092
3 - Note: We can create local kakfa topic using this command 
kafka-topics.sh --create \
  --topic email-notifications \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1

4 - Note - however in proudction we don't do this way, rather we follow kakfaConfig way;
5 - verify kafka topic is created or not: 
  cd ~/kafka && 
  bin/kafka-topics.sh \
  --list \
  --bootstrap-server localhost:9092

6:verify topic details: 
bin/kafka-topics.sh \
  --describe \
  --topic signup-email-notification \
  --bootstrap-server localhost:9092

```




